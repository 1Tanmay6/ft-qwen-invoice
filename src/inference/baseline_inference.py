from transformers import AutoModelForCausalLM, AutoTokenizer
from pathlib import Path
import torch
from utils.config_utils.schemas import InferenceConfig, ModelParamsConfig, DataConfig


class BaselineInferenceUtility:
    def __init__(self, cfg: InferenceConfig):
        self._data: Path = Path(cfg.data.test)
        self._system_prompt: Path = Path(cfg.system_prompt)
        self._params: ModelParamsConfig = cfg.params
        self._device = "cuda" if torch.cuda.is_available() else "cpu"
        self._tokenizer = None
        self._model = None

    def initialise_tokenizer(self) -> AutoTokenizer:
        self._tokenizer = AutoTokenizer.from_pretrained(self._params.model)
        return self._tokenizer

    def initialise_model(self) -> AutoModelForCausalLM:
        self._model = AutoModelForCausalLM.from_pretrained(
            self._params.model, device_map=self._device
        )
        return self._model

    def _construct_chat_template(self, ocr_text: str) -> list[dict[str, str]]:
        with open(self._system_prompt.as_posix(), "r", encoding="utf-8") as file:
            system_prompt = file.read()

        return [
            {"role": "user", "content": system_prompt.format_map(
                {
                    "ocr_text": ocr_text
                }
            )}
        ]

    def _construct_prompt(self, ocr_text: str):
        prompt = self._tokenizer.apply_chat_template(
            self._construct_chat_template(ocr_text=ocr_text),
            add_generation_prompt=True,
            tokenize=False,
        )

        if not self._params.thinking:
            if not prompt.endswith("<think>\n"):
                prefilled_prompt = prompt + "<think>Must obey the output format</think>\n\n"
            else:
                prefilled_prompt = prompt + "</think>\n\n"

        inputs = self._tokenizer(
            prefilled_prompt if not self._params.thinking else prompt,
            add_special_tokens=False,
            return_tensors="pt",
        ).to(self._device)
        return inputs

    def infer(self, ocr_text: str, raw: bool = False, decode: bool = True):

        inputs = self._construct_prompt(ocr_text=ocr_text)
        outputs = self._model.generate(
            **inputs,
            do_sample=self._params.do_sample,
            num_beams=self._params.num_beams,
            max_new_tokens=self._params.max_sequence_length
        )

        if decode:
            generated_output = outputs[0][inputs["input_ids"].shape[1]:]
            output_str = self._tokenizer.decode(generated_output)
            print(
                f"Generated_tokens: {outputs.shape[1] - inputs['input_ids'].shape[1]}")
        else:
            return {
                "raw": generated_output
            }

        if raw:
            return {
                "decoded_text": output_str,
                "raw": generated_output
            }
        else:
            return {
                "decoded_text": output_str
            }
