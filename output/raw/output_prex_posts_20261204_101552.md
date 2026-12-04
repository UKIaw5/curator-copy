**Millie 2: Technical Analysis of On-Device 177B-Parameter LLM Streaming**

**1. Executive Summary**
Millie 2 is a novel inference framework and model optimization technique that enables the execution of a 177-billion-parameter Large Language Model (LLM) with a 1-million-token context window on mobile devices limited to 12 GB of RAM. By decoupling the physical storage requirements from the logical context size through aggressive weight and attention data streaming, Millie 2 achieves real-time inference speeds of 9.9–14.1 tokens per second on an iPhone 18 Pro. This approach resolves the fundamental memory bottleneck of running frontier-scale models on edge hardware, making ultra-long-context reasoning, coding, and agentic tasks viable on smartphones without cloud dependency.

**2. Core Mechanisms and Architecture**

*   **Memory Footprint vs. Context Scale**
    *   **Logical Model Size:** 177 Billion parameters.
    *   **Data Footprint:** The compressed weights and attention data for a 1-million-token context occupy **69.5 GB** of logical storage.
    *   **Physical Constraint:** Runs on a device with only **12 GB of RAM** (specifically tested on iPhone 18 Pro).
    *   **Resolution:** The system dynamically streams weights and attention blocks into the limited RAM, swapping out data that is no longer immediately required for the current generation step.

*   **Weight Streaming: Expert Selection Prediction**
    *   Millie 2 utilizes a Mixture of Experts (MoE) architecture where not all parameters are active for every token.
    *   **Predictive Loading:** The system predicts which specific "experts" (sub-networks) a layer will require before computation begins.
    *   **Residency Biasing:** The scheduler prioritizes loading experts whose weights are already resident in RAM, minimizing costly disk-to-RAM transfers.
    *   **Overlapping I/O and Compute:** Missing weight blocks are fetched from storage concurrently with the computation of earlier layers, hiding latency.

*   **Attention Data Streaming: Residency-Biased Attention (RBA)**
    *   Standard attention mechanisms require accessing the full Key-Value (KV) cache for every token, which is infeasible for 1M tokens on mobile RAM.
    *   **RBA Protocol:**
        1.  **Index Scoring:** An earlier layer computes a state to score a compact index of the full historical context.
        2.  **Residency Bonus:** The scoring algorithm applies a specific bonus to blocks whose Keys and Values are already stored in RAM, favoring data that is cheap to access.
        3.  **Selective Fetching:** The system fetches only the missing blocks identified as critical by the scorer while earlier layers are computing.
        4.  **Final Attention:** The destination layer computes attention using the per-token Keys and Values of the selected blocks, ensuring high relevance without loading the entire 1M-token history.

*   **Training and Quality Preservation**
    *   **Fixed Weights:** The compressed base weights are kept fixed to save memory.
    *   **Shared Scale Training:** The model is fine-tuned by training only the **shared scales** under the exact same expert-selection and attention-streaming constraints used during on-device inference.
    *   **Result:** This alignment prevents the "training-inference gap," ensuring that the model learns to produce high-quality outputs even when forced to use a subset of its parameters and history due to memory constraints.

**3. Performance Metrics and Benchmarks**

*   **Inference Speed (iPhone 18 Pro):**
    *   **Short Context Generation:** **14.1 tokens/second**.
    *   **Long Context Query:** **9.9 tokens/second** when answering questions based on a 1-million-token document.
*   **Benchmark Parity:**
    *   The Millie 2 model scores **close to its parent model** (the non-compressed, full-context version) across four key domains:
        1.  Reasoning
        2.  Coding
        3.  Instruction-following
        4.  Agentic benchmarks
*   **Use Case Validation:**
    *   Successfully evaluated for **browser agents** and **Android agents** performing complex tasks with model inference happening entirely on the phone.

**4. Why This Matters to Developers**

*   **Privacy and Offline Capability:** Developers can build applications that process sensitive, private, or proprietary documents (up to 1M tokens) entirely on the user's device, eliminating data leakage risks associated with cloud API calls.
*   **Latency and Cost Reduction:** Streaming a 177B parameter model locally avoids network latency and per-token API costs. The 9.9–14.1 tokens/s speed is sufficient for interactive chat and agentic loops on modern mobile hardware.
*   **Unified Development Experience:** The framework supports both iOS (iPhone 18 Pro) and Android, allowing developers to target a wide range of mobile devices without backend infrastructure for inference.
*   **Agentic AI on Edge:** The ability to run complex agentic tasks (multi-step reasoning, tool use) locally enables new classes of mobile applications, such as personal AI assistants that can maintain long-term conversational context without draining the user's network data or incurring cloud fees.
*   **Memory-Efficient MoE Design:** The RBA and predictive expert loading techniques provide a blueprint for other developers to implement memory-efficient inference for MoE models on constrained hardware, moving beyond simple quantization to dynamic data management.

**5. Conclusion**
Millie 2 demonstrates that the physical memory limit of mobile devices is no longer a hard barrier for frontier-scale LLMs. By integrating predictive weight streaming with Residency-Biased Attention, the system effectively treats the phone's storage as an extension of its RAM, enabling 177B parameter models to operate with million-token contexts at interactive speeds. This marks a significant shift toward fully offline, private, and powerful AI capabilities on standard consumer mobile devices.

Source: https://huggingface.co/papers/2611.41874

<<<CURATOR_ITEM_BOUNDARY>>>

**Technical Summary: Grounded Policy Learning (GPL) for Computer Use Agents**

**Overview and Problem Definition**
This paper addresses a critical failure mode in multi-modal Large Language Model (LLM)-based Computer Use Agents (CUAs). While current CUAs can perceive screenshots and operate desktop applications over long horizons, they frequently generate actions that are logically plausible for the task instruction but are not grounded in the specific visual state of the current screen.

The root cause is identified as a bias inherited from imitation learning on human demonstrations. In human datasets, nearly every action has the intended effect, allowing models to infer the next step based primarily on the task instruction and historical action context, effectively bypassing the need to read the current screen. GPL is introduced as a reinforcement learning (RL) framework designed to penalize this "blind" prediction and reward actions that are strictly consistent with the visual evidence present in the screenshot.

**Methodology: How Grounded Policy Learning Works**
The core mechanism of GPL is a counterfactual training strategy designed to force the agent to rely on visual input rather than contextual priors.

*   **Counterfactual State Pairs:** The framework constructs training pairs where the task instruction and the history of previous actions remain constant. The variable element is the current visual state.
*   **Realistic Perturbations:** To create the negative variant in each pair, the system applies specific, realistic edits to either the visual or textual description of the screen:
    *   **Visual Edit:** One interface element in the screenshot is replaced with a similar element taken from a different screenshot.
    *   **Textual Edit:** One sentence in the agent’s pre-action screen description is replaced with a sentence describing the *previous* or *next* screen state.
*   **Reward Signal:** The agent is rewarded only if its action is consistent with the *specific* screenshot/description provided. By contrasting the correct screen with a modified variant, the model learns that the visual input is the primary determinant of the correct action, breaking the dependency on instruction-only heuristics.

**New Benchmark: CUASense**
The authors introduce **CUASense**, a novel benchmark designed to explicitly measure screen sensitivity.

*   **Metric:** The **Screen Sensitivity Index (SSI)**.
*   **Definition:** SSI quantifies how significantly a CUA’s chosen action changes when only the current screenshot is edited (while keeping the instruction and history fixed).
*   **Purpose:** Unlike standard success-rate benchmarks that may allow agents to "guess" the correct action based on task logic, SSI specifically tests whether the agent is actually reading the screen.

**Key Results and Metrics**
GPL demonstrates significant improvements in both task success and visual grounding with minimal training data (only 1K AgentNet demonstrations).

*   **OSWorld-Verified Success Rate:**
    *   **Qwen3.5-9B:** Improved from **37.6%** to **48.0%**.
    *   **UI-Venus-2-9B:** Improved from **63.6%** to **68.3%**.
*   **Screen Sensitivity Index (SSI) on Qwen3.5-9B:**
    *   Increased from **54.7** to **63.0**.
*   **Impact:** These results indicate that forcing grounded action selection not only improves the likelihood of completing the task correctly but also significantly enhances the model’s ability to distinguish between visually similar interface states.

**Why This Matters to Developers**
1.  **Reliability in Dynamic Environments:** In real-world desktop automation, UIs change constantly (pop-ups, dynamic content, different OS themes). Agents that rely on instruction priors fail when the screen deviates from the "expected" state. GPL makes agents robust to these variations.
2.  **Reduced Hallucination:** By enforcing screen-grounding, developers can reduce the rate of "plausible but wrong" actions (e.g., clicking a button that doesn’t exist because it was in the training data, or clicking the wrong similar button).
3.  **Efficiency:** The framework requires only a small amount of additional data (1K demos) for fine-tuning, making it a cost-effective upgrade for existing CUA pipelines.
4.  **Better Evaluation Metrics:** The introduction of CUASense provides developers with a new diagnostic tool to isolate and measure the visual perception capabilities of their agents separately from their logical reasoning capabilities.

**Source:**
https://arxiv.org/abs/2612.04357v1

<<<CURATOR_ITEM_BOUNDARY>>>

**System Overview: Cadence**

Cadence is a per-step control mechanism designed for Large Language Model (LLM) serving systems that utilize Speculative Decoding (SD). It addresses a critical inefficiency in standard SD implementations where the pursuit of aggregate mean throughput introduces unfair latency distribution among concurrent requests. By introducing a "speculation externality" constraint, Cadence ensures that no individual request suffers a net latency regression compared to standard Autoregressive (AR) decoding, even under high-load batch processing conditions.

**The Problem: Speculation Externality**

*   **Mechanism of Inefficiency:** In standard SD, a small draft model generates multiple tokens, which the target model verifies in a single parallel pass. While this increases aggregate throughput, it creates a shared cost structure: every request in the batch must wait for the full decoding step.
*   **The "Externality" Cost:** If one request has a long chain of accepted draft tokens, the decoding step latency increases for *all* requests in the batch. However, only the specific request with the long draft chain benefits from the extra tokens; the others receive no additional tokens for that step but pay the full latency cost.
*   **Request Regression:** Requests with low draft token acceptance rates end up slower than if they had used pure AR decoding (which guarantees one token per step with minimal overhead). This is defined as a "regression."
    *   *Baseline Observation:* In SGLang’s default SD (SGL-SD) with 112 concurrent requests, the system achieves a 13% throughput gain over AR decoding, but **26% of individual requests experience latency regression**.

**How Cadence Works**

Cadence operates as a per-step controller that dynamically manages the speculation depth to balance throughput and fairness. It relies on the mathematical property that every speculative step must generate at least one token per request (the base AR step). Therefore, the maximum additional latency a step can impose on any request is the latency of the speculative verification minus the latency of a single AR step.

1.  **Latency Capping via Delay Bound:**
    *   Cadence calculates the "delay" for each request, defined as the time lost compared to a standard AR step.
    *   Since the base AR step latency is known and fixed, Cadence determines a maximum allowable step latency.
    *   The controller identifies the request in the current batch that is closest to exceeding its acceptable delay cap. This request dictates the maximum latency budget for the entire step.

2.  **All-or-None Floor (Guaranteed Utility):**
    *   To ensure that the speculative step is never a loss for any request, Cadence enforces a "floor."
    *   If there is latency headroom within the calculated cap, the system **must** verify at least the first draft token for every request. This guarantees that every request receives at least the same utility as AR decoding, preventing immediate regression.

3.  **Utility-Driven Token Selection:**
    *   After satisfying the floor (first token for all), Cadence fills the remaining latency budget with additional draft tokens.
    *   It uses a single, pre-computed **offline acceptance curve** (valid for all requests in the batch) to estimate the probability of draft token acceptance.
    *   The controller selects the combination of draft tokens that maximizes an operator-defined utility function (balancing throughput gain against latency risk) within the strict latency cap.
    *   This process is performed for each decoding step, allowing dynamic adaptation to varying acceptance rates over time.

**Key Metrics and Benchmarks**

Evaluated on **Qwen3-32B** under high-load conditions (average of **33.8 requests/s**):

*   **Throughput Improvement:**
    *   **1.30x** higher throughput compared to pure AR decoding.
    *   **1.26x** higher throughput compared to SGL-SD (SGLang’s default speculative decoding).
*   **Latency Fairness (Regression Rate):**
    *   **SGL-SD:** 31.4% of requests experienced latency regression.
    *   **Cadence:** Reduced regression rate to **0.53%**.

**Why This Matters to Developers**

*   **SLA Compliance:** In production environments, Service Level Agreements (SLAs) are often defined per-request (e.g., Time To First Token or Inter-Token Latency). Standard SD can violate these SLAs for a significant portion of users (up to 31% in the benchmark) while improving average metrics. Cadence eliminates this trade-off, making SD viable for latency-sensitive production workloads.
*   **Resource Efficiency:** By preventing "wasted" speculative work that leads to regression, Cadence allows operators to safely enable aggressive speculation without monitoring complex per-request latency outliers.
*   **Operator Control:** The utility function allows developers to tune the system for specific business needs (e.g., prioritizing extreme throughput vs. consistent low latency) without altering the core model architecture.
*   **Simplicity:** The use of a single, shared offline acceptance curve simplifies implementation compared to per-request dynamic profiling, reducing overhead in high-concurrency serving frameworks like SGLang.

Source: https://arxiv.org/abs/2612.04294v1

<<<CURATOR_ITEM_BOUNDARY>>>

**Technical Summary: FantasticML Benchmark and Evaluation Framework**

**1. Overview and Context**
*   **Problem Identification:** The article addresses a critical gap in AI evaluation: while Large Language Models (LLMs) achieve superhuman performance in fields with strict verification mechanisms (e.g., mathematics, theoretical computer science), they lack comparable breakthroughs in empirical Machine Learning (ML). The primary bottleneck is the absence of trustworthy, expert-verified validation methods for ML research progress.
*   **Current Limitations of Existing Tools:** Most existing AI-driven ML benchmarks suffer from significant quality control issues. They are often generated automatically or via crowdsourcing with limited domain expert involvement, leading to recent audits identifying widespread flaws in their validity.
*   **Solution:** The authors introduce **FantasticML**, a high-rigor benchmark situated at the active frontier of ML research in 2026, designed to test LLMs on the most significant and active research questions in the field.

**2. Architecture and Methodology**
*   **Task Composition:** FantasticML consists of **48 tasks** covering major subfields of ML. Each task is engineered to re-establish the current state of the art by requiring the reproduction of competing methods up to the latest SOTA.
*   **Expert Verification Protocol:** Unlike crowdsourced benchmarks, FantasticML enforces a strict validation standard:
    *   **Minimum Expert Involvement:** At least **two experts** from the relevant specific subfield are deeply involved in every aspect of each task (design, validation, and review).
    *   **Field Standards:** Tasks are held to the internal standards of the specific ML subfield, ensuring that "progress" is defined by domain-specific metrics rather than generic proxy measures.
*   **Environment Design:** The evaluation environment is robust against gaming:
    *   **Generalization and Transfer:** Tests whether models can apply learned concepts to novel contexts rather than overfitting to specific dataset quirks.
    *   **Reward Hacking Resilience:** The environment is designed to withstand agents manipulating the scoring mechanism without achieving genuine research insight.
    *   **Modifiability:** Agents are permitted to modify any component related to the question, simulating real-world research iteration.
*   **Novel Scoring Rule:** The paper proposes the first scoring rule that models how a research field actually progresses **without heuristic anchors**. This suggests a metric-based approach that avoids arbitrary baselines, potentially measuring relative improvement or methodological novelty directly.

**3. Key Findings and Performance Analysis**
*   **State-of-the-Art Outperformance:** Frontier LLMs demonstrate the ability to develop methods that **outperform the human state of the art** on nearly every one of the 48 tasks.
*   **Nature of Improvements:**
    *   **Novelty:** Expert review identified some non-trivial improvements and a few genuinely new mechanisms.
    *   **Limitation (Breadth vs. Depth):** Most generated methods exhibit **breadth rather than depth**. The models tend to exploit existing techniques and combinatorial search without deeply diagnosing *why* existing human methods fall short.
*   **Headroom:** Despite outperforming current human SOTA, all tasks still leave "ample headroom," indicating that LLMs have not yet saturated the potential for improvement in these specific research questions.

**4. Supplementary Tool: FanML-Alchemy**
*   **Purpose:** To facilitate more efficient model development and reduce computational costs associated with full agent runs.
*   **Function:** **FanML-Alchemy** is a lightweight question-answering dataset.
*   **Metric:** It predicts a model's performance on FantasticML tasks **without requiring actual agent runs**. This allows for rapid prototyping and screening of model capabilities before committing to expensive, full-environment evaluations.

**5. Strategic Significance for Developers and Researchers**
*   **Reliable Evaluation:** Provides a trusted, expert-verified environment for testing LLMs in empirical ML, moving beyond flawed automatic benchmarks.
*   **Living Benchmark:** FantasticML is maintained as an open, living benchmark that tracks progress on each research question over time, allowing for longitudinal analysis of model capability growth.
*   **Efficient Development Pipeline:** The integration of **FanML-Alchemy** offers a two-stage evaluation strategy: use the lightweight dataset for rapid screening, then validate top candidates with the full FantasticML environment. This optimizes R&D cycles for teams developing AI-driven research tools.

**Source:** https://huggingface.co/papers/2612.03329

<<<CURATOR_ITEM_BOUNDARY>>>

**Technical Summary: CodecMem – Fast and Adaptive Visual Memory for Video and World Models**

**Overview and Core Contribution**
CodecMem is a specialized, adaptive video compression codec designed to optimize long-context inference for generative video models and World Action Models (WAMs). It addresses the computational bottleneck of dense attention mechanisms over extensive temporal histories by replacing token-level processing with a motion-compensated tubelet representation. The system achieves inference speeds exceeding 100 fps while maintaining superior memory retention for tasks requiring long-term spatial and temporal consistency.

**Architectural Mechanism: How It Works**
The core innovation lies in the first motion-compensated tubelet codec tailored specifically for generative video architectures. Unlike standard video codecs or static latent representations, CodecMem operates dynamically based on temporal dependencies:

*   **Motion-Compensated Warping:** Instead of processing every frame independently, the codec warps its own reconstruction of the previous frame using estimated optical flow. This creates a baseline prediction of the current frame based on historical data.
*   **Adaptive Residual Encoding:** The codec analyzes where the warped previous frame fails to predict the current observation (i.e., areas of high residual error). It then stores additional multi-scale "tubelets" (volumetric data blocks) only in these regions of discrepancy. This results in a highly compressed, adaptive memory representation that focuses computational resources only on novel or changing visual information.
*   **Substitution for Dense Attention:** In standard transformer-based video models, long contexts require self-attention over every token of every past frame, leading to quadratic computational complexity. CodecMem conditions the model on this compressed codec memory spanning the entire history, effectively decoupling the memory representation from the raw token stream. This allows the model to access long-range temporal dependencies without the FLOP overhead of dense attention.

**Performance Metrics and Benchmarks**
CodecMem demonstrates significant efficiency and accuracy advantages in joint testing of retrieval, tracking, and spatial memory:

*   **Computational Efficiency:** Reduces inference FLOPs by **18x** compared to dense attention mechanisms while maintaining or improving performance.
*   **Speed:** Achieves operational speeds of **100+ fps**, making it viable for real-time or near-real-time applications.
*   **Benchmark Leadership:** Ranked **first among 12 compressed-memory baselines** on a comprehensive benchmark testing up to **60 seconds** of context.
*   **Generalization Capability:** Surpasses dense attention baselines in tracking tasks beyond the original training length, indicating robust extrapolation of spatial memory.
*   **Robotic Policy Learning:** Learns the best long-context policy among World Action Models (WAMs) on the **RoboMME** benchmark, supporting in-context learning across multiple trials.

**Strategic Importance for Developers**
For developers building generative video applications, autonomous agents, or world simulators, CodecMem offers critical advantages:

*   **Scalability of Context:** Enables the use of much longer video histories (60s+) without prohibitive GPU memory or compute costs, which is essential for complex scene understanding and long-horizon planning.
*   **Cost-Effective Long-Form Generation:** Preserves subject consistency and spatial integrity in long video generation at a significantly lower computational cost than dense attention, making long-form content generation economically viable.
*   **Enhanced World Modeling:** By improving long-context policies in World Action Models, it facilitates more stable and accurate interaction in simulated or real-world robotic environments, where memory of past states is critical for decision-making.
*   **In-Context Learning:** Supports multi-trial in-context learning, allowing models to refine their behavior based on repeated observations without fine-tuning, which is valuable for adaptive AI agents.

**Key Takeaway**
CodecMem represents a paradigm shift in how video models handle temporal context, moving from computationally expensive token-dense attention to an adaptive, motion-aware compressed memory system. It provides a practical, high-performance solution for developers requiring long-context video understanding and generation with real-time speed constraints.

Source: https://huggingface.co/papers/2612.04174

<<<CURATOR_ITEM_BOUNDARY>>>

**Technical Summary: Double Conditioning Architecture (DCA)**

**Overview and Purpose**
The Double Conditioning Architecture (DCA) is a hybrid, modular neural framework designed to refine existing multi-horizon demand forecasts rather than generating them from scratch. It addresses the specific challenges of temporal accuracy and cumulative demand volume estimation in scenarios where an initial predictive signal is already available. Unlike end-to-end forecasting models, DCA functions as a post-processing or refinement layer that optimizes the output of diverse forecasting methods by applying volumetric adjustments and deviation control relative to that external signal.

**Architectural Mechanisms**
The DCA architecture operates through a "double conditioning" mechanism that integrates two primary neural components:
*   **Conditioned Neural Mechanisms:** These processes accept predictive signals generated by various base forecasting methods (such as Deep Learning or Time Series Transformers) as input features.
*   **Volumetric Adjustment and Deviation Control:** The architecture applies controlled corrections to the forecast, specifically targeting the alignment between cumulative forecasted volumes and observed demand. This ensures that while the model may adjust individual time-step predictions, the total volume over the horizon remains accurate relative to the external signal.
*   **Hybrid Modularity:** DCA is designed to be agnostic to the source of the initial signal, allowing it to be appended to diverse backend architectures.

**Experimental Setup and Configurations**
The study evaluated DCA across three distinct neural configurations to demonstrate its compatibility with different backbone architectures:
1.  **DNN-LSTM-DCA:** Combining a Deep Neural Network and Long Short-Term Memory network with the DCA refinement layer.
2.  **TCN-Transformer-DCA:** Utilizing a Temporal Convolutional Network and Transformer architecture.
3.  **TSMixer-TimeXer-DCA:** Integrating TSMixer and TimeXer models.

**Data and Methodology**
*   **Datasets:** The evaluation utilized nine heterogeneous datasets to test robustness across different demand characteristics.
*   **Temporal Partitions:** Three distinct temporal partitions were used to validate the model's stability over time.
*   **Forecasting Horizon:** A twelve-period forecasting horizon was maintained across all experiments.
*   **Baseline Signal Generation:** The initial predictive signal required by the DCA’s conditioning mechanism was obtained using the **Overall Weighted Average (OWA)** selection method.

**Performance Metrics and Results**
The performance assessment relied on a specific combination of metrics to balance point accuracy with volume consistency:
*   **Global Relative Accuracy (GRA):** A key indicator of agreement between cumulative forecasted and observed demand volumes. DCA showed consolidated descriptive improvements in this metric.
*   **Weighted Absolute Percentage Error (WAPE):** Aggregated WAPE reductions were found to be statistically significant, indicating improved precision in individual forecast points.
*   **Symmetric Mean Absolute Percentage Error (sMAPE):** Similar to WAPE, sMAPE showed statistically significant aggregate reductions.

**Strategic Importance for Developers**
*   **Enhancement over Replacement:** Developers can leverage DCA as a drop-in refinement module for existing forecasting pipelines, rather than replacing high-computational-cost base models.
*   **Volume Consistency:** In supply chain and inventory planning, total volume accuracy is often more critical than per-day accuracy. DCA’s focus on GRA and volumetric adjustment directly addresses this business need.
*   **Modularity:** The ability to attach DCA to diverse backbones (LSTM, Transformer, TimeXer) allows teams to optimize their existing infrastructure without a complete architectural overhaul.
*   **Robustness:** The demonstrated statistical significance in error reduction across heterogeneous datasets suggests the architecture is generalizable, though performance nuances depend on specific demand characteristics.

**Source:** https://arxiv.org/abs/2612.04348v1