# --- 1. TEXT ---

LING_3_2_FLASH = {
	'description': "Ling 3.2 Flash is a hybrid reasoning model from inclusionAI that accepts text and image input, with a 1M-token context window and up to 200 images per request. Thinking can be switched off per request.",
	'input': { "text", "image" },
	'context': "1M",
	'url': "inclusionai/ling-3.2-flash:free",
	'tokens': "127B",
	'by': "inclusionAI",
	'output': { "text" },
	'active': "active",
	'skills': { }
}

ERNIE_5_5_FLASH_PREVIEW = {
	'description': "ERNIE 5.5 Flash Preview is the latest foundation model in the ERNIE family, with comprehensive improvements in coding, agentic capabilities, knowledge work, and deep research. It has 280 billion total parameters, activates 14 billion parameters per token, and supports a context window of 1 million tokens. Its new architecture combines strong model capabilities with efficient inference, delivering generation speeds of more than 200 tokens per second.",
	'input': { "text" },
	'context': "1M",
	'url': "baidu/ernie-5.5-flash-preview:free",
	'tokens': "2.04T",
	'by': "baidu",
	'output': { "text" },
	'active': "active",
	'skills': { "programming #43" }
}

INKLING_2_SMALL = {
	'description': "Inkling 2 Small is an open-weight multimodal mixture-of-experts reasoning model from Thinking Machines Lab, with 17B active parameters out of 594B total. It is the first model in the second Inkling generation. It was trained with reinforcement learning on long-horizon coding tasks across many agent harnesses, and is suited for agentic coding, autonomous research, agentic knowledge work and retrieval-augmented generation, with English and general multilingual support. It accepts text and image input (no audio), supports tool calling and variable reasoning effort, and has a 1M-token context window.",
	'input': { "text", "image" },
	'context': "1M",
	'url': "thinkingmachines/inkling-2-small:free",
	'tokens': "1.12T",
	'by': "thinking machines",
	'output': { "text" },
	'active': "active",
	'skills': { "programming #45", "trivia #42" }
}

LMF3_1_7B = {
	'description': "A compact 1.7B-parameter text model with a 256K-token context, post-trained for agents, tool calling, and structured outputs. It reasons before it answers. Prompts and outputs may be retained and used to train Liquid models.",
	'input': { "text" },
	'context': "262K",
	'url': "liquid/lfm-3-1.7b:free",
	'tokens': "42.2B",
	'by': "liquid",
	'output': { "text" },
	'active': "active",
	'skills': { }
}

PARTICLE_1 = {
	'description': "Particle-1 is a token-efficient agentic coding model from Particle AI, post-trained on DeepSeek V4.1 Flash. It is suited for software engineering work such as terminal workflows, codebase changes, and data engineering tasks, and is trained to complete them with substantially fewer reasoning and tool-call tokens while keeping accuracy close to its base model.",
	'input': { "text", "image" },
	'context': "1M",
	'url': "particle-ai/particle-1:free",
	'tokens': "376B",
	'by': "particle-ai",
	'output': { "text" },
	'active': "active",
	'skills': { "programming #46", "science #37" }
}

FLINT = {
	'description': "Flint is an open-weight mixture-of-experts model from Recursive, with about 2.5B active parameters out of 40B total, built by Recursive's autoresearch system Eureka Machine for coding agents. It is suited for investigating codebases, fixing bugs, implementing features, and writing tests.",
	'input': { "text" },
	'context': "262K",
	'url': "recursive/flint-v1.0:free",
	'tokens': "144B",
	'by': "recursive",
	'output': { "text" },
	'active': "active",
	'skills': { }
}

NEMOTRON_3_5_SUPER_VL = {
	'description': "NVIDIA Nemotron 3.5 Super VL is an open multimodal mixture-of-experts model from NVIDIA, with 12B active parameters out of 120B total. It takes text, images, documents, GUI screenshots, and video as input and returns text, and is built for long-running agents that combine visual understanding with reasoning and tool use. It uses a hybrid Mamba-Transformer architecture with multi-token prediction and supports a 1M-token context. Typical uses include document intelligence, web research, coding validation, customer service, and video understanding. Reasoning is on by default and can be turned off or given a token budget.",
	'input': { "text", "image", "video" },
	'context': "1M",
	'url': "nvidia/nemotron-3.5-super-vl:free",
	'tokens': "3.07T",
	'by': "nvidia",
	'output': { "text" },
	'active': "active",
	'skills': { "programming #37" }
}

DOTS3_NOTE_PREVIEW = {
	'description': "Dots3-Note Preview is an open-weight mixture-of-experts model from Dots Studio, with 16B active parameters out of 280B total. It is the lightest model in the Dots 3 family and is suited for reasoning, coding, multimodal understanding, long-context processing, and multi-step agent workflows.",
	'input': { "text", "image" },
	'context': "512K",
	'url': "dots-studio/dots-3-note-preview:free",
	'tokens': "750B",
	'by': "dots-studio",
	'output': { "text" },
	'active': "active",
	'skills': { }
}

NEMOTRON_3_5_LIGHTNING = {
	'description': "NVIDIA Nemotron 3.5 Lightning is an open mixture-of-experts model from NVIDIA, with 3B active parameters out of 30B total. It is suited for high-throughput agentic workloads and specialized tasks that benefit from domain-specific customization.",
	'input': { "text" },
	'context': "1M",
	'url': "nvidia/nemotron-3.5-lightning:free",
	'tokens': "1.18T",
	'by': "nvidia",
	'output': { "text" },
	'active': "active",
	'skills': { "programming #44" }
}

NORTH_MINI_CODE = {
	'description': "North Mini Code is Cohere's first agentic coding model and the debut of its North family. A sparse mixture-of-experts model with 30B total parameters and 3B active, it is optimized for code generation, agentic software engineering, and terminal tasks, and is trained to generalize across agent harnesses such as OpenCode and SWE-Agent. It offers a 256K-token context window with up to 64K tokens of output, supports interleaved reasoning and tool use via JSON schema, and is released open-weight under the Apache 2.0 license. Its small active-parameter footprint enables low-latency inference, including on local hardware.",
	'input': { "text" },
	'context': "256K",
	'url': "cohere/north-mini-code:free",
	'tokens': "195b",
	'by': "cohere",
	'output': { "text" },
	'active': "active",
	'skills': { "programming #" }
}

NEMOTRON_3_ULTRA = {
	'description': "NVIDIA Nemotron 3 Ultra is an open frontier-reasoning and orchestration model from NVIDIA, with 55B active parameters out of 550B total (MoE). Built on a hybrid Transformer-Mamba mixture-of-experts architecture, it supports text input and output with a context window of up to 1M tokens. It is suited for long-running agentic workflows, including agent orchestration, coding agents, deep research, and complex enterprise tasks. It is particularly strong at multi-step reasoning and planning, with high-throughput inference designed for high-volume agent pipelines. It is part of the NVIDIA Nemotron family of open models for agentic AI.",
	'input': { "text" },
	'context': "1M",
	'url': "nvidia/nemotron-3-ultra-550b-a55b:free",
	'tokens': "3.29T",
	'by': "nvidia",
	'output': { "text" },
	'active': "active",
	'skills': { "programming #38", "technology #48", "trivia #49" }
}

NEMOTRON_3_NANO_OMNI = {
	'description': "NVIDIA Nemotron™ 3 Nano Omni is a 30B-A3B open multimodal model designed to function as a perception and context sub-agent in enterprise agent systems. It accepts text, image, video, and audio inputs and produces text output, enabling agents to perceive and reason across modalities in a single inference loop. Built on a hybrid MoE Transformer-Mamba architecture with Conv3D video layers and Efficient Video Sampling (EVS), it delivers approximately 2× higher throughput and 2.5× lower compute for video reasoning versus separate vision + speech pipelines. It supports up to 300K context length and a 16,384 reasoning budget, with extended thinking enabled via reasoning.enabled on OpenRouter.",
	'input': { "text", "audio", "image", "video" },
	'context': "256K",
	'url': "nvidia/nemotron-3-nano-omni-30b-a3b-reasoning:free",
	'tokens': "100B",
	'by': "nvidia",
	'output': { "text" },
	'active': "active",
	'skills': { }
}

GEMMA_4_26B_A4B = {
	'description': "Gemma 4 26B A4B IT is an instruction-tuned Mixture-of-Experts (MoE) model from Google DeepMind. Despite 25.2B total parameters, only 3.8B activate per token during inference — delivering near-31B quality at a fraction of the compute cost. Supports multimodal input including text, images, and video (up to 60s at 1fps). Features a 256K token context window, native function calling, configurable thinking/reasoning mode, and structured output support. Released under Apache 2.0.",
	'input': { "text", "image", "video" },
	'context': "262K",
	'url': "google/gemma-4-26b-a4b-it:free",
	'tokens': "769M",
	'by': "google",
	'output': { "text" },
	'active': "active",
	'skills': { }
}

GEMMA_4_31B = {
	'description': "Gemma 4 31B Instruct is Google DeepMind's 30.7B dense multimodal model supporting text and image input with text output. Features a 256K token context window, configurable thinking/reasoning mode, native function calling, and multilingual support across 140+ languages. Strong on coding, reasoning, and document understanding tasks. Apache 2.0 license.",
	'input': { "text", "image", "video" },
	'context': "262K",
	'url': "google/gemma-4-31b-it:free",
	'tokens': "502M",
	'by': "google",
	'output': { "text" },
	'active': "active",
	'skills': { }
}

# --- 2. SPEECH ---

S2_1_PRO_FREE = {
	'description': "S2.1 Pro Free is the no-cost variant of Fish Audio S2.1 Pro, intended for testing, prototyping, and low-volume applications. It provides the same synthesis capabilities without production latency or availability guarantees.",
	'input': { "text" },
	'context': "",
	'url': "fish-audio/s2.1-pro-free:free",
	'tokens': "14.8M",
	'by': "fish-audio",
	'output': { "speech" },
	'active': "active",
	'skills': { }
}

# --- 3. DECISIONS ---

DECIDER_FLASH_V1_3 = {
	'description': "Decider Flash V1.3 is a decision model from Perplexity, a smaller, lower-cost sibling of Decider V1.3 with the same API contract. Instead of generating text, it reads content passed as state (text, JSON, or images) and returns typed, probabilistic answers to one or more named questions in a single request: the probability of yes for a yes/no question (noul), a probability for every option plus the most likely one (choice, up to 255 options), or a probability for every level of an ordered rubric plus the expected score (score). It suits high-volume classification, routing, and moderation where application code thresholds the returned numbers rather than parsing a chat reply. It also adds locate, served on the Extractions route, pulling text and list fields out of text state with source spans and confidences.",
	'input': { "text", "image" },
	'context': "262K",
	'url': "perplexity/pplx-decider-flash-v1.3:free",
	'tokens': "20.1B",
	'by': "perplexity",
	'output': { "decisions" },
	'active': "active",
	'skills': { "health #21" }
}

DECIDER_V1_3 = {
	'description': "Decider V1.3 is a decision model from Perplexity, succeeding Decider V1.2. Instead of generating text, it reads content passed as state (text, JSON, or images) and returns typed, probabilistic answers to one or more named questions in a single request: the probability of yes for a yes/no question (noul), a probability for every option plus the most likely one (choice, up to 255 options), or a probability for every level of an ordered rubric plus the expected score (score). It is built for classification, routing, moderation, and rubric grading where application code thresholds the returned numbers rather than parsing a chat reply. V1.3 also adds locate, served on the Extractions route: it pulls text and list fields out of text state and returns each value with its source span and a confidence. For a smaller, lower-cost option with the same contract, see Decider Flash V1.3.",
	'input': { "text", "image" },
	'context': "262K",
	'url': "perplexity/pplx-decider-v1.3:free",
	'tokens': "105B",
	'by': "perplexity",
	'output': { "decisions" },
	'active': "active",
	'skills': { "academia #14", "health #46", "legal #11", "translation #28", "trivia #18" }
}

SPAN_01_LITE_FREE = {
	'description': "Span-01 Lite is the free, lighter tier of Span-01, a behavior scoring model from Respan. It returns, for each plain-language behavior you define, the probability that the behavior is present in a conversation span, and is suited for high-volume evaluation and monitoring where cost matters more than peak accuracy.",
	'input': { "text" },
	'context': "",
	'url': "respan/span-01-lite:free",
	'tokens': "437M",
	'by': "respan",
	'output': { "decisions" },
	'active': "active",
	'skills': { }
}

# --- 4. EMBEDDINGS ---

NEMOTRON_3_5_EMBED_1B = {
	'description': "Nemotron 3.5 Embed 1B is a multimodal embedding model from NVIDIA for multilingual retrieval over text and document page images (tables, charts, infographics). Queries are text and documents can be text, an image, or both. It returns 2048-dim vectors that can be truncated, and shares the text embedding space of Nemotron 3 Embed 1B.",
	'input': { "text", "image" },
	'context': "33K",
	'url': "nvidia/nemotron-3.5-embed-1b:free",
	'tokens': "325M",
	'by': "nvidia",
	'output': { "embeddings" },
	'active': "active",
	'skills': { }
}

NEMOTRON_3_5_EMBED_8B = {
	'description': "Nemotron 3.5 Embed 8B is a multimodal embedding model from NVIDIA for multilingual retrieval over text and document page images (tables, charts, infographics). Queries are text and documents can be text, an image, or both. It returns 4096-dim vectors that can be truncated, and shares the text embedding space of Nemotron 3 Embed 8B.",
	'input': { "text", "image" },
	'context': "33K",
	'url': "nvidia/nemotron-3.5-embed-8b:free",
	'tokens': "577M",
	'by': "nvidia",
	'output': { "embeddings" },
	'active': "active",
	'skills': { }
}

NEMOTRON_3_EMBED_1B = {
	'description': "NVIDIA Nemotron 3 Embed 1B is an open text embedding model from NVIDIA, optimized for high-throughput, low-latency retrieval. It is suited for enterprise search, RAG, code retrieval, and agentic retrieval workflows, retaining more than 95% of the 8B model’s accuracy in a smaller deployment footprint.",
	'input': { "text" },
	'context': "4K",
	'url': "nvidia/nemotron-3-embed-1b:free",
	'tokens': "659M",
	'by': "nvidia",
	'output': { "embeddings" },
	'active': "active",
	'skills': { }
}

# --- 5. RERANK ---

NEMOTRON_3_5_RERANK_8B = {
	'description': "",
	'input': { "text", "image" },
	'context': "33K",
	'url': "nvidia/nemotron-3.5-rerank-8b:free",
	'tokens': "881M",
	'by': "nvidia",
	'output': { "rerank" },
	'active': "active",
	'skills': { }
}

LLAMA_NEMOTRON_RERANK_VL_1B_V2 = {
	'description': "Llama Nemotron Rerank VL 1B V2 is a 1.7B multimodal reranking model from NVIDIA. It evaluates the relevance of document images and text against user queries, designed for vision RAG pipelines handling charts, tables, infographics, and mixed-media documents. Functions as a cross-encoder that accepts text queries paired with image, text, or combined document inputs, delivering approximately 6-7% recall improvements over embedding-only baselines on visual document retrieval benchmarks.",
	'input': { "text", "image" },
	'context': "10K",
	'url': "nvidia/llama-nemotron-rerank-vl-1b-v2:free",
	'tokens': "1.56B",
	'by': "nvidia",
	'output': { "rerank" },
	'active': "active",
	'skills': { }
}

# --- MODELS ---
TEXT_MODELS = [
	LING_3_2_FLASH,
	ERNIE_5_5_FLASH_PREVIEW,
	INKLING_2_SMALL,
	LMF3_1_7B,
	PARTICLE_1,
	FLINT,
	NEMOTRON_3_5_SUPER_VL,
	DOTS3_NOTE_PREVIEW,
	NEMOTRON_3_5_LIGHTNING,
	NORTH_MINI_CODE,
	NEMOTRON_3_ULTRA,
	NEMOTRON_3_NANO_OMNI,
	GEMMA_4_26B_A4B,
	GEMMA_4_31B
]

SPEECH_MODELS = [
	S2_1_PRO_FREE
]

DECiSION_MODELS = [
	DECIDER_FLASH_V1_3,
	DECIDER_V1_3,
	SPAN_01_LITE_FREE
]

EMBEDDING_MODELS = [
	NEMOTRON_3_EMBED_1B,
	NEMOTRON_3_5_EMBED_8B,
	NEMOTRON_3_5_EMBED_1B
]

RERANK_MODELS = [
	NEMOTRON_3_5_RERANK_8B,
	LLAMA_NEMOTRON_RERANK_VL_1B_V2
]