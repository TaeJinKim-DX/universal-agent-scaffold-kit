Excerpt: Provider/config mentions found in /root/test/agent-scaffold-infra-prompt.md

- Hardcoding restriction: 'Do NOT hardcode domain I/O schemas, endpoints, database tables, or model/provider names.'
- LLM runtime: 'LiteLLM Gateway (primary) with fallback chain configured in infra'
- Config and profiles: 'Config: .env + optional profile override (.env.dev/.env.stg/.env.prod) with strict validation'
- Provider SDKs: 'No provider-specific SDKs in app code.'
- Infra config: 'infra/litellm/config.yaml must define: one primary model alias (hub-primary), one fallback alias (hub-fallback), a fallback chain.'
- Architecture note: 'Client -> Adapter -> Orchestration (LangGraph) -> LLM Gateway -> Provider(s)'
- Model alias naming: 'LLM_GATEWAY_MODEL_ALIAS (do NOT call it a provider/model name)'
