class Config:
    ISABELLE_CONNECTOR_NAME = "demo"
    ISABELLE_WORKING_DIRECTORY = "./isabelle_working_dir"
    SYMBOL_JOB_WORKERS = 1
    FINETUNED_MODEL_NAME = (
        "yalhessi/lemexp-task1-v3-template_small_nodefs-deepseek-coder-1.3b-base-8lr-12epochs-normal-eos"
    )
    PURE_NEURAL_MODEL_NAME = (
        "yalhessi/lemexp-task1-v3-lemma_object_small_nodefs-deepseek-coder-1.3b-base-8lr-12epochs-no-eos"
    )
    FINETUNED_BASE_MODEL_NAME = "deepseek-ai/deepseek-coder-1.3b-base"
    LLM_DEVICE_MAP = "auto"
    LLM_TRUST_REMOTE_CODE = False
    LLM_MAX_SEQ_LENGTH = 1024
    LLM_INPUT_TRUNCATION_BUFFER = 200
    LLM_MAX_NEW_TOKENS = 192
    ROUGHSPEC_IMPORT_PATH = "template-eval/RoughSpec"
    ROUGHSPEC_TIMEOUT_SECONDS = 60
    ROUGHSPEC_MAX_CANDIDATES = 100
    WARMUP_ON_START = True
