# OpsAgent — AI Data Quality Assistant
A Python prototype that lets an LLM call a read-only CSV validation tool and explain data quality findings. Uses synthetic data only; no employer code or data.

## Run
Python 3.10+, no dependencies.

```sh
python agent.py --offline
python -m unittest -v
export OPENAI_API_KEY='your-key' # set locally; never commit
export OPENAI_MODEL='your-tool-capable-model'
python agent.py 'Find duplicates and invalid values'
```

Flow: user question → LLM → constrained tool call → Python CSV validation → structured findings → LLM explanation. The tool cannot write files or execute arbitrary commands. The loop is capped at four model requests. Offline mode is deterministic validation, not AI. Unit tests mock the model; live API integration requires a valid key and compatible model and has not been tested here. Do not send confidential data to an external model.
