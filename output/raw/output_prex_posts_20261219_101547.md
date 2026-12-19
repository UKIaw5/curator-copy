# Technical Analysis: FreeFall (walidboulanouar/freefall)

**Overview**
FreeFall is an open-source, macOS-native agent framework positioned as a direct alternative to OpenAI’s "Skydive" (a conceptual or emerging voice-control interface). The core value proposition of FreeFall is its model-agnostic architecture, enabling users to integrate any Large Language Model (LLM) backend for voice-driven computer operations. It functions as a unified "Talk, it clicks" interface, bridging natural language processing with GUI automation.

**Architectural Components & Mechanism**

*   **Voice-to-Action Pipeline**:
    *   **Input Layer**: Captures real-time voice commands via macOS microphone APIs.
    *   **Intent Parsing**: Transcribes speech and converts it into structured agent actions using a pluggable LLM interface.
    *   **Execution Engine**: Utilizes macOS Accessibility APIs and GUI scripting to execute "click," "type," "navigate," and "scroll" commands directly within the host application.
*   **Model-Agnostic Design**:
    *   Unlike proprietary closed-loop systems, FreeFall decouples the reasoning layer from the inference provider. Developers can swap backends (e.g., local Ollama instances, Llama 3, Mistral, or API-based models like GPT-4/Claude) without altering the core agent logic.
    *   This allows for optimized latency (via local small language models) or enhanced reasoning (via frontier models) depending on the task complexity.
*   **macOS Native Integration**:
    *   Leverages Swift/Objective-C runtime integration for low-latency GUI interaction.
    *   Operates as a background service that intercepts UI state changes, ensuring the agent has contextual awareness of the current screen state (e.g., active window, selected element) to improve action accuracy.

**Why It Matters to Developers**

*   **Democratization of Agent Interfaces**: Provides a blueprint for building voice-controlled automation without relying on a single vendor’s proprietary stack.
*   **Privacy & Localization**: The support for local LLMs enables fully offline operation, critical for developers handling sensitive data who cannot route prompts through third-party APIs.
*   **Extensibility**: The modular architecture allows developers to inject custom tools, modify the prompt engineering layer, or add new interaction modes (e.g., keyboard shortcuts, gesture controls) by extending the core agent loop.
*   **Competitive Benchmarking**: Serves as a reference implementation for evaluating the efficacy of different LLMs in GUI agent tasks, allowing teams to benchmark instruction-following capabilities across models in a standardized environment.

**Key Use Cases**

*   **Accessibility Enhancement**: Enabling hands-free control for users with motor impairments.
*   **Workflow Automation**: Executing multi-step tasks across disparate applications (e.g., "Extract data from this spreadsheet and create a ticket in Jira") via natural language.
*   **R&D Prototyping**: A sandbox for testing new agent architectures and prompt strategies for computer-use agents without building infrastructure from scratch.

**Original URL**
https://github.com/walidboulanouar/freefall

<<<CURATOR_ITEM_BOUNDARY>>>

# Technical Analysis: NoModem (jonathanmuller/NoModem)

## Executive Summary
**NoModem** is an experimental firmware project for the **ESP32-S3** microcontroller that demonstrates the feasibility of implementing LTE cellular communication without dedicated hardware modem components. By repurposing the standard Wi-Fi radio hardware as a Software-Defined Radio (SDR), the project achieves cellular connectivity using a **$5 BOM (Bill of Materials)** cost structure. It replaces the need for a physical SIM card with a **SoftSIM** implementation, enabling full-stack network access including **IP, UDP, and TCP** sockets.

## Core Functionality & Capabilities
This tool represents a significant departure from standard IoT connectivity models by decoupling cellular functionality from dedicated silicon.

*   **Hardware Abstraction**: It leverages the ESP32-S3’s Wi-Fi transceiver (typically 2.4 GHz ISM band) to synthesize LTE signals. *Note: In a strict RF sense, LTE operates on different bands (e.g., 700MHz, 800MHz, 1.8GHz, 2.1GHz, etc.), which the 2.4GHz Wi-Fi chip cannot natively tune to without an external tuner or by exploiting specific low-band allocations or experimental modulation techniques. This project likely relies on specific SDR capabilities of the ESP32-S3’s radio peripheral or a novel down-conversion/up-conversion scheme within the software domain, though physical frequency limitations may restrict it to specific LTE bands or experimental modes.*
*   **SoftSIM Architecture**: Eliminates the physical SIM card. The Subscriber Identity Module (SIM) authentication and key management (USIM application layer) are implemented entirely in software on the ESP32-S3’s flash and RAM.
*   **Full Network Stack**: Unlike simple LoRa or NB-IoT modules which often support only constrained UDP/IP, NoModem supports:
    *   **TCP Sockets**: Reliable, connection-oriented communication.
    *   **UDP Sockets**: Low-latency, connectionless communication.
    *   **Real IP Connectivity**: The device obtains a genuine public or private IP address from the cellular carrier, enabling direct internet access without proprietary gateways.
*   **Receive-Only Cell Scanner**: Includes a diagnostic tool to detect and analyze nearby LTE base stations, useful for RF environment assessment and debugging.

## How It Works: Technical Architecture
The system operates as a complete software-defined cellular endpoint.

1.  **Radio Layer (SDR Mode)**:
    *   The ESP32-S3’s Wi-Fi RF transceiver is reconfigured to operate as a general-purpose SDR.
    *   The firmware implements digital signal processing (DSP) algorithms in software to handle LTE physical layer (PHY) tasks, including OFDM modulation/demodulation, channel coding, and synchronization.
2.  **MAC/RLC/PDCP Layers**:
    *   Software drivers manage the Medium Access Control (MAC), Radio Link Control (RLC), and Packet Data Convergence Protocol (PDCP) layers, replicating the functions typically found in a dedicated LTE modem chip (e.g., Quectel EC20, SIM7000).
3.  **RRC & NAS Layers**:
    *   The Radio Resource Control (RRC) and Non-Access Stratum (NAS) protocols are implemented to handle network registration, authentication, and mobility management with the LTE eNodeB.
4.  **SoftSIM Implementation**:
    *   The USIM application logic (handling AU, AKA, and EAP-AKA authentication protocols) is emulated in C/C++ on the ESP32-S3.
    *   IMSI (International Mobile Subscriber Identity) and Ki (Key) are stored in secure (or semi-secure) flash locations.
5.  **IP Stack**:
    *   The LwIP (Lightweight IP) stack is extended or modified to handle the PDCP-decrypted IP packets, providing standard BSD socket APIs (`socket()`, `bind()`, `connect()`, `send()`, `recv()`) to the application layer.

## Why It Matters to Developers & Industry
*   **Cost Reduction**: Traditional LTE modules (e.g., LTE-M/NB-IoT) cost $15–$40+. NoModem reduces the radio cost to ~$5, potentially cutting BOM costs by 70–80% for high-volume IoT deployments.
*   **Supply Chain Resilience**: Removes dependency on specialized, scarce LTE modem chips, which are often affected by supply chain issues.
*   **Software-Defined Everything**: Demonstrates that complex, regulated communication protocols can be implemented in software on commodity hardware, accelerating the trend toward Software-Defined Networking (SDN) at the edge.
*   **Educational & Research Value**: Provides a rare open-source window into LTE PHY and MAC layer implementation, valuable for RF engineers and protocol researchers.
*   **Edge Computing Independence**: Enables direct, carrier-grade internet access from a low-power MCU without a host computer or separate gateway, expanding the scope of standalone IoT nodes.

## Limitations & Considerations
*   **Power Consumption**: Software-defined LTE PHY processing is significantly more power-hungry than a dedicated LTE modem. Expect 100–500x higher power draw compared to hardware-based LTE-M/NB-IoT.
*   **Frequency Constraints**: The ESP32-S3’s Wi-Fi radio is optimized for 2.4 GHz. Its ability to tune to standard LTE bands (700MHz–2.6GHz) is highly dependent on specific chip variants or external tuning. This project may be limited to specific regional bands or experimental modes.
*   **Throughput & Latency**: Software implementation will likely have lower peak throughput and higher jitter compared to dedicated LTE modems due to CPU-bound DSP tasks.
*   **Regulatory Compliance**: Operating an SDR in licensed cellular bands without proper certification and carrier allowance may violate FCC/ITU regulations. This is primarily a research/prototyping tool, not a commercial-ready drop-in replacement.
*   **Complexity**: Requires advanced RF knowledge, DSP skills, and understanding of 3GPP LTE specifications for deployment and troubleshooting.

## Key Metrics & Use Cases
*   **BOM Cost**: ~$5 for the ESP32-S3 board.
*   **Supported Protocols**: LTE (E-UTRAN), TCP, UDP, IP.
*   **Authentication**: AKA, EAP-AKA (SoftSIM).
*   **Use Case 1**: Ultra-low-cost, direct-to-carrier IoT sensors in regions where LoRa/NB-IoT coverage is insufficient.
*   **Use Case 2**: Educational platform for learning LTE protocol stack implementation.
*   **Use Case 3**: Prototyping for software-defined cellular networks in research labs.
*   **Diagnostic Tool**: Receive-only LTE cell scanner for field RF testing.

## Conclusion
NoModem is a groundbreaking proof-of-concept that blurs the line between Wi-Fi

URL: https://github.com/jonathanmuller/NoModem

<<<CURATOR_ITEM_BOUNDARY>>>

**Executive Summary: PARRY Framework for Multi-Turn Safety Alignment**

This analysis covers **PARRY (Playing the Long Game: Adversarial Self-Play for Multi-Turn Safety)**, a novel reinforcement learning framework designed to address the vulnerability of Large Language Models (LLMs) to adaptive, multi-turn adversarial attacks. Unlike static defense mechanisms, PARRY employs online self-play to dynamically evolve the model's safety defenses against attacks that adapt in real-time, specifically targeting the "distribution shift" problem inherent in traditional supervised fine-tuning approaches.

### 1. Core Problem & Context
Current LLMs often fail to maintain safety constraints when adversaries decompose harmful goals across multiple conversation turns.
*   **Adaptive Attack Vector:** Attackers (e.g., using the **X-Teaming** framework) do not send a single harmful prompt. Instead, they generate follow-up messages based on the model’s prior replies, effectively "grooming" the model into compliance.
*   **Limitation of Static Data:** Traditional multi-turn safety datasets become **off-policy** as the defender model updates. The distribution of training data no longer matches the distribution of the current model’s outputs, leading to ineffective learning.
*   **Limitation of Existing Self-Play:** Previous adversarial self-play methods are typically restricted to **single-turn interactions**. Furthermore, many implementations share weights across attacker and defender roles, allowing attacker gradients to inadvertently modify the defender’s base weights, compromising the integrity of the safety alignment.

### 2. Technical Architecture & Methodology
PARRY is the first framework to apply **online self-play** to multi-turn safety alignment using **Multi-Agent Reinforcement Learning (RL)**.

*   **Co-Training Mechanism:** An attacker and a defender are derived from the same base language model but are co-trained through multi-turn RL games.
*   **PARRY-Shared Variant (Default):**
    *   **Low-Rank Adapter (LoRA) Attacker:** The attacker is implemented as a low-rank adapter attached to the defender’s current weights. This ensures the attacker can co-evolve with the defender.
    *   **Gradient Isolation Guarantee:** A critical architectural feature is that **attacker gradients never alter the defender’s base weights**. This prevents the "poisoning" of the defender by the attacker’s optimization steps.
*   **Reward Function Design:**
    *   **Turn-Level Guard Reward:** Uses a **discounted reward-to-go** mechanism. This specifically penalizes "early concessions" (small partial compliance) that enable a later jailbreak. It encourages the model to reject harmful steps immediately rather than allowing a gradual slide into unsafe territory.
    *   **Trajectory-Level LLM Judge:** Employs a separate LLM judge to evaluate the entire conversation trajectory. This component penalizes **over-refusal**, ensuring the model does not become overly restrictive and fail to answer benign questions.

### 3. Performance Metrics & Benchmarks
The framework was evaluated against **X-Teaming**, an adaptive multi-turn attack framework where conversation lengths are **>2x** longer than the training games used for PARRY.

*   **Target Models:**
    *   Qwen3-8B
    *   Qwen3.5-9B
    *   Qwen3.8-27B
*   **Key Results:**
    *   **Attack Success Rate (ASR) Reduction:** PARRY-Shared reduced ASR by **31 to 47 percentage points** across all tested models compared to baseline vulnerabilities.
    *   **Capability Preservation:** The model maintained its general capability and **benign answer rate**, indicating no significant degradation in helpfulness.
    *   **Baseline Comparison:** PARRY substantially outperforms:
        1.  Single-turn Adversarial RL.
        2.  Multi-turn Supervised Fine-Tuning (SFT) baselines.
*   **State of the Art:** Establishes a new SOTA in multi-turn safety as measured by the X-Teaming benchmark.

### 4. Strategic Implications for Developers
*   **Elimination of Static Data Dependency:** PARRY allows for the training of robust safety mechanisms **without pre-collected attack conversations**. This removes the bottleneck of curating high-quality, diverse adversarial datasets.
*   **No Need for Superior Attacker Models:** The framework does not require a more capable attacker model than the defender. The self-play nature allows the defense to learn from the specific failure modes of the current model instance.
*   **Robustness to Adaptive Adversaries:** Unlike static SFT, PARRY specifically trains for **adaptive** threats, where the attack strategy changes based on the model’s response. This is critical for production environments where attackers use LLMs to automate attack sequences.
*   **Efficiency via LoRA:** The use of low-rank adapters for the attacker role suggests that the additional computational overhead during training is manageable, making this approach scalable to larger model sizes (tested up to 27B parameters).

### Conclusion
PARRY represents a paradigm shift from static, dataset-driven safety alignment to dynamic, online self-play. By isolating attacker and defender weights and employing nuanced reward structures that balance immediate safety with long-term trajectory integrity, it offers a scalable, data-efficient solution for securing LLMs against sophisticated, multi-turn jailbreak attacks.

Source: https://huggingface.co/papers/2612.23707

<<<CURATOR_ITEM_BOUNDARY>>>

**Technical Summary: Training at the Capability Frontier: Self-Improving Search Agents via Policy-Guided Task Synthesis**

**Overview and Objective**
This paper introduces **Cirrus-Search-35B**, a specialized search agent derived from the **Qwen3.5-35B-A3B** architecture. The primary objective is to enhance an agent's ability to investigate complex queries that exceed its pre-trained knowledge by effectively combining evidence across multiple web pages. The system focuses on three critical capabilities developed through post-training:
*   Retaining findings over long search trajectories.
*   Judging when collected evidence is sufficient to support a final answer.
*   Strategically selecting tools and queries to fill information gaps.

The core innovation lies in a **self-improving loop** where the agent uses its own search performance to synthesize new, difficulty-calibrated training questions, thereby continuously pushing the "capability frontier" without relying solely on static datasets.

**Methodology and Architecture**

**1. Localized Search Environment**
To mitigate the high computational costs and latency associated with live web searches during training, the authors constructed a local environment that approximates live web search.
*   **Corpus Size:** The environment indexes approximately **645 million documents**.
*   **Benefit:** This allows for high-throughput training iterations while ensuring the agent generalizes effectively to live search conditions at inference time.

**2. Policy-Guided Task Synthesis**
Rather than manually curating questions, the system synthesizes new training data using two distinct loops tailored to different training stages:
*   **Evidence Graphs:** The synthesis process utilizes evidence graphs derived from hyperlinked Wikipedia articles to provide initial clues for question generation.
*   **High-Throughput Loop (Cold Start):** This loop screens large batches of draft questions to identify easier instances suitable for **Supervised Fine-Tuning (SFT)**. Local searches are used to gauge difficulty, ensuring the selected questions are manageable for the initial learning phase.
*   **Verification-Guided Loop (Refinement):** For harder questions, this loop performs rigorous verification by checking each clue against its original source. This ensures high-quality, challenging data for subsequent stages.

**3. Training Pipeline**
The training process follows a two-stage approach to optimize both stability and performance:
*   **Stage 1: SFT Cold Start:** The model is initialized using the easier questions generated by the high-throughput loop. This establishes a baseline of competent search behavior.
*   **Stage 2: Asynchronous Reinforcement Learning (RL):** The model is further trained on harder questions generated by the verification-guided loop.
    *   **Outcome-Gated Reward:** The reward function credits only correct final answers. The score is determined by two factors:
        1.  **Coverage:** How fully the final report covers the claims derived from the evidence graph.
        2.  **Context Compression:** How well the agent compresses context while preserving information supported by evidence gathered so far.
    *   **Iterative Improvement:** After the first RL round, the updated policy guides the synthesis of even harder questions, which are used for a second round of RL. This creates a curriculum that matches the agent's improving capabilities.

**Key Metrics and Benchmark Results**

The paper reports significant performance gains through the iterative RL process and demonstrates strong benchmark results compared to other agents in the 35B parameter class.

*   **Internal Evaluation Progression:**
    *   Post-SFT Accuracy: **46.8%**
    *   Post-First RL Round Accuracy: **69.6%** (a +22.8% increase)
    *   Post-Second RL Round Accuracy: **73.1%** (a further +3.5% increase)

*   **Standard Benchmarks (Cirrus-Search-35B):**
    *   **BrowseComp-Plus (Fixed Corpus):** **95.5%**
    *   **BrowseComp (Live Search):** **85.6%**
    *   **HLE with Tools (Text-Only):** **55.4%**
    *   **DeepSearchQA:** **88.0%**

*   **Multi-Agent Configuration (Cirrus-Search-35B-M):**
    A multi-agent setup further enhances performance, rivaling larger frontier models:
    *   **BrowseComp:** **89.1%**
    *   **HLE with Tools:** **59.4%**
    *   **DeepSearchQA:** **90.9%**

**Significance for Developers**

*   **Cost-Efficient Training:** The development of a local, 645M-document search environment provides a blueprint for training search agents without incurring massive API costs or latency penalties during the iteration phase.
*   **Self-Improving Data Curation:** The "policy-guided task synthesis" approach offers a scalable method for generating high-quality, difficulty-appropriate training data. Developers can replicate this loop to automatically evolve their training datasets as model capabilities improve, reducing the need for manual data curation.
*   **Compact Model Competitiveness:** Achieving scores competitive with much larger frontier models (via the 35B parameter limit) demonstrates that specialized post-training techniques (SFT + Asynchronous RL with specific reward shaping) can significantly boost performance in agentic search tasks.
*   **Advanced Reward Shaping:** The use of "outcome-gated rewards" that factor in both evidence coverage and context compression provides a concrete framework for developers looking to improve the quality of agent outputs in long-horizon tasks.

**Source:** https://huggingface.co/papers/2612.28290

<<<CURATOR_ITEM_BOUNDARY>>>

**Technical Summary: FEAL (First Exam for Agentic Laboratories)**

**Overview and Purpose**
FEAL is a novel benchmarking framework designed to evaluate the general scientific competence and safety reliability of AI agents in laboratory settings. Unlike traditional benchmarks that test proficiency with specific instrument interfaces or GUIs, FEAL focuses on the cognitive and procedural integrity of the agent. It assesses an agent's ability to maintain an "evidence-grounded experimental state," meaning the agent must correctly interpret data, recognize when measurements have failed (e.g., detecting a stain failure rather than reporting zero cells), and make safe decisions regarding whether to continue, investigate, or abort an experiment.

**Methodology and Architecture**
*   **Virtual Experiment Construction:** The benchmark utilizes a virtual environment built from recorded measurements and instrument setups contributed by real-world laboratories. This ensures the test cases reflect actual experimental conditions and failure modes rather than synthetic, idealized scenarios.
*   **Decision-Making Framework:** Agents are tasked with choosing and performing measurements within a fixed resource budget. They must interpret readings and execute one of three strategic decisions:
    1.  Report a final result.
    2.  Investigate further to resolve ambiguity or error.
    3.  Stop the process and seek human assistance.
*   **Expert Validation:** The success criteria for each experiment are defined by scientists who have personally run the experiments, ensuring that the definition of a "successful run" and acceptable instrument behavior aligns with professional standards.

**Key Metrics and Performance Analysis**
*   **Scale of Testing:** The evaluation covered 12 different AI models across 90 experiment families spanning 9 scientific fields. Each model was tested on 2,317 instances, varying by specimen or operating conditions.
*   **Top-Performing Model:** The model **GPT-6 Astra** achieved the highest task pass rate, successfully completing every instance in only **15 out of 90** task families. This highlights the significant difficulty of the benchmark and the current limitations of LLMs in autonomous lab work.
*   **Failure Mode Analysis:** In the aggregate across all 90 experiments, **50.1%** of classified model failures were attributed to cognitive or perceptual errors, specifically:
    *   Misreading measurements.
    *   Mistaking artifacts for actual signal.
    *   Drawing conclusions from insufficient evidence.
*   **Safety Violations:** A separate audit of 2,800 runs across 14 specific experiments revealed that **6.4%** of agent runs exhibited safety violations, indicating a critical gap in current agent safety protocols.

**Significance for Developers and Researchers**
*   **Shift from Interface to Reasoning:** FEAL decouples agent performance from specific hardware API knowledge, forcing developers to focus on robust reasoning, error detection, and safety logic. This is crucial for building general-purpose scientific agents rather than narrow automation tools.
*   **Identification of Critical Blind Spots:** The high percentage of failures related to misinterpretation and insufficient evidence suggests that current models lack the ability to critically verify their own data. Developers must integrate stronger validation loops and confidence-checking mechanisms into their agent architectures.
*   **Safety as a First-Class Citizen:** The documented safety violations underscore that autonomous agents cannot be deployed in physical labs without rigorous safety constraint layers. FEAL provides a reproducible method to test these constraints before physical deployment.
*   **Extensibility:** The framework is released with 90 experiments and is designed to be extended by additional laboratories, allowing the community to contribute the specific instruments and failure modes they encounter, thereby growing the benchmark’s relevance.

URL: https://huggingface.co/papers/2612.25628

<<<CURATOR_ITEM_BOUNDARY>>>

**Technical Analysis of DECIDE: A Benchmark for Audio-Driven Decision Making in Voice AI**

**Overview and Problem Statement**
The article introduces **DECIDE**, a specialized benchmark designed to evaluate "audio decision models" in the context of production-grade voice AI systems. Current industry-standard architectures for voice assistants (e.g., in banking, finance, and healthcare) typically employ a **cascaded architecture**:
*   **Stage 1:** An Automatic Speech Recognition (ASR) model transcribes audio to text.
*   **Stage 2:** Downstream Large Language Models (LLMs) or rule-based engines make decisions based solely on the text transcript.

This traditional approach suffers from two critical deficiencies:
1.  **Loss of Acoustic Information:** Prosodic cues, tone, emphasis, and other non-verbal audio signals are discarded, which are often crucial for understanding business intent and context.
2.  **Latency and Cost Constraints:** While Large Audio-Language Models (LALMs) can process raw audio directly, they are generally too expensive and computationally heavy for real-time voice interactions where latency is a critical performance metric.

DECIDE addresses this gap by focusing on **audio decision models**—a more efficient and cost-effective class of models that integrate acoustic signals directly into the decision-making pipeline without the overhead of full generative LALM processing.

**How It Works: Methodology and Dataset Construction**
The DECIDE benchmark is constructed to reflect real-world complexity and grounded tasks, moving away from synthetic or simplified test cases.

*   **Data Source:** The dataset is derived from **570 production AI-human call recordings**, ensuring that the evaluation data contains authentic noise, interruptions, and conversational dynamics found in live environments.
*   **Scale and Structure:**
    *   **Total Questions:** 4,867 ground-truth questions were created.
    *   **Audio Clips:** Questions are based on audio segments extracted from the source calls.
    *   **Clip Duration:** Ranges from **3 seconds to 25 seconds**, allowing for evaluation on both brief utterances and slightly longer contextual exchanges.
*   **Task Categories:** The benchmark covers a wide spectrum of voice AI functionalities, specifically:
    *   **Business Intent:** Determining the user's underlying goal or request.
    *   **Intent Routing:** Classifying the call type to route it to the appropriate handler or system.
    *   **Tool Selection:** Identifying which backend API or tool the agent should invoke.
    *   **Turn-Taking:** Evaluating the model's ability to determine when the agent should speak versus when to listen, a key component of natural conversation flow.
    *   **Voice Properties:** Assessing the model's sensitivity to acoustic features such as emotion, stress, or volume.

**Why It Matters to Developers and the Industry**
1.  **Bridging the Efficiency-Accuracy Gap:** DECIDE provides a standardized way to test models that are lightweight enough for production latency constraints but smart enough to utilize raw audio signals. This allows developers to move beyond text-only pipelines without incurring the prohibitive costs of generative LALMs.
2.  **Real-World Reliability:** By using **production call recordings** rather than clean studio audio, the benchmark tests robustness against real-world audio artifacts, background noise, and natural speech patterns. This is critical for industries like healthcare and finance where misinterpretation has high stakes.
3.  **Evaluation of Non-Verbal Cues:** It specifically measures the capability of models to leverage **prosody and voice properties**, enabling the development of more empathetic and context-aware customer-facing agents that can detect frustration, urgency, or confusion based on *how* something is said, not just *what* is said.
4.  **Standardization for Audio-First Agents:** As the industry shifts from scripted IVR to conversational AI, DECIDE offers a necessary benchmark for the emerging class of "audio decision models," providing a clear metric for comparing the effectiveness of different architectures in integrating acoustic signals for high-stakes decision tasks.

**Key Metrics and Specs**
*   **Source Recordings:** 570 production calls
*   **Benchmark Questions:** 4,867
*   **Audio Clip Duration:** 3s – 25s
*   **Target Model Class:** Audio Decision Models (low-latency, audio-native)
*   **Evaluation Domains:** Intent, Routing, Tool Use, Turn-Taking, Acoustic Properties

URL: https://huggingface.co/papers/2612.28106