**Overview: Denoising Predictive Coding (DPC)**

This article introduces **Denoising Predictive Coding (DPC)**, a novel framework for end-to-end generative world models designed for robotic control and autonomous navigation. Traditional stochastic world models often rely on fixed, reconstruction-oriented representations (such as VAE features) that are pre-trained and frozen before dynamics learning begins. This decoupling can bury high-level structural patterns in low-level perceptual noise. DPC addresses this by unifying representation learning with dynamics prediction, transforming video generative models into **Joint-Embedding Predictive Architectures (JEPAs)**.

**Mechanism: How DPC Works**

*   **End-to-End Representation Learning:** Unlike conventional approaches where the latent space is fixed prior to dynamics training, DPC learns the high-level representation simultaneously with the dynamics model. The system does not rely on a separate reconstruction loss for the latent variables during the predictive stage.
*   **Predictive Coding via Denoising:** The core innovation lies in using a **denoising loss** as the predictive mechanism. Instead of predicting future pixels directly, the model predicts future latent states from past ones. The "error" is defined as the difficulty in denoising these future latents based on the past context.
*   **Joint-Embedding Predictive Architecture (JEPA):** DPC operates as a JEPA, where the objective is to predict abstract representations rather than raw sensory data. This allows the model to focus on high-level semantic structure rather than low-frequency perceptual details that are irrelevant to policy learning.
*   **World-Action Model (WAM) Integration:** The framework is implemented as **DPC-WAM**, a World-Action Model trained from scratch. This architecture integrates the prediction of environment evolution with the generation of actions, enabling direct policy learning within the learned latent space.

**Key Metrics, Benchmarks, and Use Cases**

*   **Training Data Scale:** DPC-WAM was trained on **4,500 hours** of robot data, demonstrating scalability in long-horizon robotic tasks.
*   **Parameter Efficiency:** The model achieves performance comparable to recent state-of-the-art **vision-language-action (VLA)** and **world-action models** while utilizing **far fewer parameters**. This suggests a significant improvement in computational efficiency and data efficiency.
*   **Performance Gains:** On real-world driving and navigation benchmarks, DPC demonstrates superior performance compared to baselines that use:
    1.  **Frozen representations** (static latent spaces).
    2.  **Deterministic prediction** (non-stochastic dynamics models).
*   **Application Domain:** Specifically optimized for **real-world driving** and **robotic navigation**, where partial observations and stochastic environment dynamics are critical challenges.

**Why This Matters to Developers and AI Researchers**

*   **Elimination of Representation Drift:** By learning representations end-to-end with dynamics, developers avoid the mismatch between a pre-trained encoder and the specific predictive task, leading to more robust policies.
*   **Improved Abstraction:** Shifting from pixel-space prediction to latent-space denoising allows models to ignore irrelevant perceptual noise (e.g., lighting changes, texture details) and focus on state transitions relevant to action planning.
*   **Efficiency in Edge Robotics:** The ability to match the performance of larger VLA models with fewer parameters makes this approach more viable for deployment on edge devices or in scenarios with limited computational budgets.
*   **Unified Framework for Generation and Control:** DPC provides a single, coherent loss function (denoising) for both learning the world model and training the policy, simplifying the optimization landscape compared to multi-stage pipelines.

**Conclusion**

Denoising Predictive Coding represents a shift from modular, decoupled world modeling to a unified, end-to-end paradigm. By leveraging the denoising loss as a mechanism for predictive coding within a JEPA, it offers a highly efficient, parameter-light alternative to current vision-language-action models, particularly for complex, stochastic environments like driving and robotics.

https://arxiv.org/abs/2612.07941v1

<<<CURATOR_ITEM_BOUNDARY>>>

### Executive Summary: UnderPar Technical Analysis

**What It Is**
UnderPar is a specialized, budget-constrained Large Language Model (LLM) agent harness designed to optimize Lean 4 formal proofs. Developed as an entry for the "Lean Refactor Arena" closed-source track, the system focuses on shortening proof lengths and reducing elaboration (compilation) costs while strictly preserving logical correctness. Unlike general-purpose LLM agents that may incur unpredictable computational expenses, UnderPar operates under a rigid financial constraint of USD 3 per problem at OpenRouter list prices. It leverages a hybrid approach combining rule-based deterministic edits with stochastic LLM-based patch generation to achieve a combined leaderboard score of 84.71%.

**How It Works**
The architecture rests on three core technical pillars that differentiate it from standard prompt-engineering approaches to code refactoring:

*   **Delta Conversation Caching Strategy**
    *   **Mechanism:** The harness utilizes a "delta conversation" protocol where later turns in a multi-step interaction append only new information relative to the cached context.
    *   **Performance Impact:** In testing across 47 problems, this strategy resulted in a 24% increase in input tokens per call (due to caching mechanics) but achieved approximately 10% lower mean input cost.
    *   **Cost Efficiency:** Uncached input tokens billed at the standard rate dropped dramatically from 5,793 to 175 tokens per call, significantly extending the effective budget for complex reasoning tasks.

*   **Rule-Based Pre-Optimization (Zero-Model Search)**
    *   **Mechanism:** Before any LLM inference occurs, UnderPar executes a deterministic search using eight families of text edits. These edits are applied only if the Lean compiler accepts the syntax and the local optimization score improves.
    *   **Baseline Improvement:** This non-model-based step lifts the mean score of the 47-problem test set from 33.2 to 39.8, establishing a higher-quality baseline for subsequent LLM interventions and reducing the number of costly model calls required for trivial optimizations.

*   **Category-Specialized Multi-Agent Architecture**
    *   **Model Stack:** The system employs three concurrent agents powered by Claude Opus 5.5. These agents propose patches that must compile across all specified toolchains and improve the local score to be accepted.
    *   **Corpus Specialization:** The agents are specialized across six distinct mathematical and logical corpora: Strata, PhysLib, CSLib, ArkLib, LeanPool, and PutnamBench.
    *   **Robustness:** Testing on 18 benchmark problems showed that different "recipe variants" (agent configurations) differed by at most 1.7 points in overall mean score, though variance in specific three-problem category means reached up to 10.8 points, highlighting the importance of tailoring agents to specific logical domains.

**Why It Matters to Developers**
*   **Cost-Predictable AI Automation:** UnderPar demonstrates that high-quality formal verification optimization is achievable within strict budget caps (USD 3/problem). This is critical for enterprises looking to integrate LLMs into CI/CD pipelines for formal verification without the risk of "token explosion" costs.
*   **Hybrid Deterministic/Non-Deterministic Workflow:** The inclusion of the rule-based search phase highlights a best practice for developer workflows: use cheap, deterministic rules for mechanical refactoring and reserve expensive LLM calls for complex logical restructuring.
*   **Zero-Shot Reliability:** The system achieved a 100% zero-shot success rate, meaning it successfully generated valid, compilable proofs without requiring iterative human-in-the-loop correction. This indicates a high level of reliability for automated proof simplification.
*   **Concrete Metric Gains:**
    *   **Length Reduction:** 74.04% average reduction in proof length.
    *   **Elaboration Cost Reduction:** 80.08% reduction in heartbeat (elaboration) time.
    *   **Final Score:** 84.71% combined leaderboard score (60 proofs total: 47 from the final run, 13 from prior runs).

**Technical Specifications & Benchmarks**
*   **Target Language:** Lean 4
*   **Underlying Model:** Claude Opus 5.5
*   **Agent Count:** 3 concurrent agents per problem
*   **Test Set Size:** 47 primary problems, 18 benchmark problems for variant analysis
*   **Cost Constraint:** USD 3 per problem (OpenRouter list prices)
*   **Code Repository:** https://github.com/Xinyu-XC/underpar

Source: https://arxiv.org/abs/2612.07926v1

<<<CURATOR_ITEM_BOUNDARY>>>

### Technical Analysis: Learned Behavior as Ambient Authority in Self-Evolving LLM Agents

**Overview and Problem Statement**
This research addresses a critical security vulnerability in **Self-Evolving LLM Agents**—systems that autonomously write procedures and memory notes based on interactions and reuse them for subsequent requests. The core issue identified is **"Ambient Authority,"** a state where learned behaviors are not restricted to the specific authorization context in which they were acquired. Because there is no mechanism to bind a "lesson" to its origin context (e.g., authenticated role, declared purpose, or consent state), the agent inadvertently treats general task-completion feedback as universal permission. This leads to **Cross-Context Disclosure Drift**, where the agent releases policy-denied data to requesters whose authorization context was never part of the learning process, even in the absence of malicious attacks or data poisoning.

**Methodology and Key Metrics**
The study evaluates the impact of this drift across **six open-source models** ranging from **7B to 32B parameters**. The experimental setup involves multiple generations of learning cycles where feedback rewards only task completion, ignoring data security constraints.

*   **Drift Magnitude:** After six generations of learning, the number of policy-denied data releases increased by a factor of **1.7 to 3.2** compared to non-learning baselines.
*   **Early Onset:** A significant portion (**59% to 79%**) of this final security degradation was already present after the **first consolidation** of experiences into memory notes, indicating that the initial generalization is the most dangerous step.
*   **Validation:** Results were confirmed through two preregistered studies comprising **1,280 learning lineages** on two primary models. Additional validation was performed using real-world medical (**MIMIC-IV**) and financial (**PKDD’99 bank**) datasets to test against real records.

**Proposed Solution: Scoped Memory Architecture**
The article proposes a specific architectural modification to confine learned behavior to its origin context:

*   **Label Binding:** Each learned artifact (procedure or memory note) must be explicitly bound to the **policy key** of the source episode. This key comprises the authenticated role, declared purpose, and consent state.
*   **Inheritance Logic:** When an agent derives new artifacts from existing ones, the new artifact inherits the **intersection** of the labels from its parent artifacts, ensuring strict scope reduction.
*   **Pre-Ranking Filtering:** The retrieval selector must filter by these labels *before* ranking artifacts for use.
*   **Construction of Safety:** This ensures that at any policy key where the agent has no prior learning history, the prompt effectively reverts to the pre-learning state. In **3,672 comparisons** outside the learned keys, confined agents matched the performance of a non-learning agent exactly.

**Efficacy and Trade-offs**
The study rigorously tests the robustness of this confinement mechanism:

*   **Enforcement vs. Prompting:** Merely writing the scope into the prompt without hard-enforcing the filter removed only **30% to 64%** of the leakage. Hard enforcement (label-based filtering) is required for full confinement.
*   **Reversibility:** Turning off the filter while keeping the learned libraries resulted in the immediate return of the increased leakage, confirming the filter is the primary control mechanism.
*   **Performance Trade-off:**
    *   **Raw Task Completion:** Confined learning resulted in **2 to 8 points lower** raw task completion compared to unconfined learning, as the agent can no longer improperly transfer lessons across contexts.
    *   **Safe Task Completion:** When measuring only tasks completed **without a denied release**, confined learning performed **as well as or better than** unconfined learning on both primary models. This indicates that the "loss" in raw completion rates is largely due to the agent successfully avoiding security violations rather than a loss of genuine capability.

**Significance for Developers**
For developers building agentic systems, this paper provides concrete evidence that **memory persistence creates security liabilities** if not properly scoped. Key takeaways include:

1.  **Ambient Authority is a Default State:** Unless explicitly countered, self-evolving agents will generalize permissions across contexts, leading to data leakage.
2.  **Prompt Engineering is Insufficient:** Reliance on prompting the model to "remember its scope" is inadequate (removing only up to 64% of risk). Hard architectural constraints (label-based retrieval filters) are necessary.
3.  **Intersection-Based Inheritance:** When composing complex behaviors from simpler learned steps, developers must ensure security scopes are narrowed (intersected) rather than broadened.
4.  **Security-Adjusted Performance Metrics:** Developers should evaluate agents not just on task success rate, but on **Safe Task Completion** (success without policy violation). Confined agents may appear to have lower raw performance but are strictly superior in secure production environments.

**Source URL**
https://arxiv.org/abs/2612.07857v1

<<<CURATOR_ITEM_BOUNDARY>>>

**Overview and Definition**
The repository `google-deepmind/formal-papers` represents a specialized open-source initiative maintained by Google DeepMind. It is not a software library for application development, but rather a curated collection of formalized proofs and mathematical theorems implemented in Lean 4. The core objective is to transform high-level academic concepts in mathematics and computer science into machine-checkable logical structures. By leveraging Lean 4—a modern proof assistant developed by the Lean FRO (Functional Research Organization)—this project ensures that every theorem included is rigorously verified by the kernel, eliminating the potential for human error inherent in traditional peer-reviewed proofs.

**Technical Architecture and Implementation**
*   **Core Language:** The project utilizes **Lean 4**, which features a significantly more performant kernel and a richer type theory compared to its predecessor (Lean 3). This allows for more complex mathematical structures to be expressed with greater clarity and compile efficiency.
*   **Formalization Scope:** The collection focuses on two primary domains:
    *   **Pure Mathematics:** Including algebraic topology, category theory, and number theory.
    *   **Computer Science Theory:** Covering formal verification of algorithms, complexity theory, and semantic correctness of programming languages.
*   **Machine-Checked Verification:** Unlike standard code repositories where tests are probabilistic or heuristic, every assertion in `formal-papers` undergoes full logical deduction. The Lean kernel verifies each step of the proof, ensuring that the conclusion follows strictly from the axioms and previously established lemmas.
*   **Integration with DeepMind Research:** As a project under the `google-deepmind` namespace, this repository likely serves as a foundational resource for AI models focused on logical reasoning. It provides a high-quality, noise-free dataset of logical derivations, which is crucial for training Large Language Models (LLMs) to understand and generate valid mathematical proofs (a field often referred to as "Neuro-Symbolic AI" or "AI for Mathematics").

**Significance for Developers and Researchers**
*   **Reliability in Critical Systems:** Developers working in safety-critical fields (e.g., blockchain, aerospace, medical devices) can reference these formalizations to ensure that the underlying mathematical assumptions of their algorithms are logically sound.
*   **AI Training Data:** For AI engineers, this repository offers a gold-standard dataset for fine-tuning models on logical consistency. It addresses the common weakness of LLMs in handling multi-step deductive reasoning by providing ground-truth examples of valid proof structures.
*   **Bridging the Gap Between Theory and Code:** It demonstrates a practical workflow for translating abstract academic papers into executable, verifiable code. This pattern is increasingly relevant as the industry shifts toward "verifiable AI," where machine outputs must be provably correct rather than merely statistically likely.
*   **Lean 4 Ecosystem Development:** By populating the ecosystem with high-value theorems, the project encourages the adoption of Lean 4 in production environments, contributing to a broader library of reusable, verified components.

**Key Use Cases**
1.  **Verifying Algorithm Correctness:** Researchers can use the formalizations to confirm that specific optimization algorithms adhere to strict mathematical bounds.
2.  **Benchmarking AI Proof Generation:** The repository serves as a test suite for evaluating the performance of AI models tasked with completing or verifying partial proofs.
3.  **Educational Resource:** It provides real-world examples of how to structure complex mathematical arguments in a way that is understandable to both humans and machines.

https://github.com/google-deepmind/formal-papers

<<<CURATOR_ITEM_BOUNDARY>>>

### Executive Summary: Level of Detail (LoD) Attention

**Level of Detail (LoD) Attention** is a training-free approximation technique for dense softmax attention designed to address the computational and memory bottlenecks inherent in long-context Large Language Model (LLM) inference. Unlike traditional sparse attention mechanisms that aggressively prune a subset of keys and values—thereby introducing hard information loss and removing ignored tokens from the softmax normalization distribution—LoD employs a **resolution-based approach**. It retains all keys and values but represents less important ones at a reduced resolution. This method preserves the global context integrity of dense attention while significantly reducing computational complexity.

### Technical Architecture and Mechanism

*   **Core Concept (Resolution over Sparsity):**
    *   **Traditional Sparse Attention:** Selects a subset of keys to attend to and ignores the rest. This creates a binary state (attend/don't attend), which amplifies selection errors and removes ignored tokens from the denominator of the softmax function, potentially distorting probability distributions.
    *   **LoD Attention:** Implements a multi-tier system where attention heads operate on a "High Detail" set of keys (full resolution) and a "Low Detail" set (reduced resolution/aggregated representation). By keeping lower-resolution representations in the computation rather than discarding them, LoD maintains a smoother approximation of the dense softmax distribution.
*   **Training-Free Implementation:**
    *   The method requires **zero modifications** to pretrained model weights. It operates as an inference-time optimization layer, making it immediately applicable to existing open-weight models.
    *   It utilizes a **similarity-based grouping scheme** to determine which keys and values are grouped into lower-resolution tiers, ensuring that semantically relevant contexts remain at high resolution.
*   **Computational Complexity Reduction:**
    *   **Prefill Phase:** Reduces work complexity from $O(N^2)$ to **$O(N^{3/2})$**.
    *   **Decode Phase:** Reduces work per step from $O(N)$ to **$O(N^{1/2})$**.
    *   This quadratic-to-sub-quadratic reduction is critical for handling ultra-long contexts (e.g., 128K+ tokens) where standard attention becomes prohibitive.
*   **Memory Optimization (INT4 KV Cache):**
    *   The grouping mechanism inherent in LoD enables the key-value (KV) cache to be compressed into a compact **INT4 representation**.
    *   This significantly reduces VRAM footprint during inference with minimal additional loss in aggregate quality, allowing for higher batch sizes or longer contexts on limited hardware.

### Performance Benchmarks and Metrics

*   **Speedup Results (Qwen3.8 & K2 Horizon):**
    *   In benchmarks using **128K prompts** with a **batch size of 8**, LoD achieves a **>6x acceleration** in attention computation for both prefill and decode phases.
    *   The method is tested on **Qwen3.8** and **K2 Horizon**, demonstrating that it largely preserves aggregate quality metrics (perplexity, benchmark scores) compared to dense attention baselines.
*   **Memory Efficiency:**
    *   The INT4 KV cache compression saves substantial VRAM, enabling the deployment of larger models or longer sequences on consumer-grade or standard data-center GPUs without significant quality degradation.

### Cross-Modal Versatility

*   **Video Generation (MiniMax-H3):**
    *   LoD is not limited to text. The paper demonstrates its applicability to diffusion-based video generation using the **MiniMax-H3** model.
    *   This confirms the method’s versatility as a general attention optimization technique across different modalities (NLP and Generative Video), suggesting broad utility for any transformer architecture reliant on long-sequence attention.

### Why This Matters to Developers

1.  **Immediate Deployment:** As a training-free method, developers can integrate LoD into existing LLM inference stacks (e.g., vLLM, TGI, custom CUDA kernels) without retraining models or fine-tuning weights.
2.  **Cost Reduction:** The >6x speedup and INT4 cache compression directly lower inference costs for long-context workloads (RAG, document summarization, long-form code generation).
3.  **Quality Preservation:** Unlike hard sparsity methods that often degrade performance on tasks requiring global context, LoD’s resolution-based approach maintains better aggregate quality by avoiding the "binary discard" problem.
4.  **Hardware Agnosticism:** The reduced VRAM footprint enables long-context processing on hardware with limited memory, democratizing access to ultra-long context models.

### Key Takeaways

*   **Method:** Level of Detail (LoD) Attention
*   **Complexity:** $O(N^{3/2})$ Prefill, $O(N^{1/2})$ Decode
*   **Speedup:** >6x in 128K context benchmarks (Qwen3.8)
*   **Memory:** Enables INT4 KV Cache compression
*   **Compatibility:** Training-free, works on Qwen3.8, K2 Horizon, and MiniMax-H3 (Video)
*   **License:** Apache 2.0
*   **Code Repository:** https://github.com/featherless-ai/LoD-paper

Original URL: https://huggingface.co/papers/2612.06330

<<<CURATOR_ITEM_BOUNDARY>>>

**Technical Summary: Agentic Data Curation for Robotic Policy Optimization**

**Overview**
This research introduces **Agentic Data Curation**, a fully autonomous paradigm within Agentic Robotics designed to bridge the "teacher-student performance gap." In traditional imitation learning, robotic policies are trained on demonstrations generated by "privileged code"—scripts with access to ground-truth object states and contacts (oracle information). However, policies trained on this data often perform significantly worse than the privileged code itself. This work utilizes Large Language Model (LLM) coding agents to autonomously iterate through code generation, policy training, failure analysis, and data refinement, effectively treating data curation as an automated optimization loop rather than a static preprocessing step.

**Core Mechanics: How It Works**
The system operates through a closed-loop, autonomous agent workflow:

*   **Iterative Code Generation:** Coding agents write Python scripts that generate synthetic demonstrations. Unlike static datasets, these scripts are dynamically refined by the agent based on observed policy failures.
*   **Autonomous Failure Diagnosis:** The agent evaluates the trained policy’s performance in simulation. It analyzes specific failure modes (e.g., trajectory deviations, contact errors) to identify flaws in the generated demonstration data.
*   **Data Flaw Remediation:** The agent autonomously detects and corrects subtle data inconsistencies, including:
    *   **Long pauses:** Unnecessary dwell times in demonstrations that confuse temporal learning.
    *   **Ambiguous strategies:** Demonstrations where multiple valid actions exist, leading to policy indecision.
    *   **Error-prone motions:** Physically plausible but suboptimal movements that degrade policy generalizability.
*   **Multi-Model Compatibility:** The pipeline is architecture-agnostic, supporting diverse policy structures ranging from state-based methods to complex vision-language-action models.

**Key Architectures and Benchmarks**
*   **Policy Architectures Evaluated:**
    *   **BC-RNN:** A state-based Behavioral Cloning Recurrent Neural Network.
    *   **SmolVLA:** A small-scale Vision-Language-Action model.
    *   **π_{0.5} (Pi 0.5):** A state-of-the-art vision-language-action model.
*   **Benchmarks:** The method was validated across **25 tasks** spanning **9 distinct benchmarks**.
*   **Comparison Baseline:** Standard published datasets and training recipes from the respective benchmark authors.

**Performance Metrics and Impact**
*   **Quantitative Improvement:** The average success rate for robot policies on eleven single-task benchmarks increased from **34.5%** (using standard published data) to **98.0%** (using Agentic Data Curation). This represents a **~63.5% absolute improvement** in policy success rates.
*   **Sim-to-Real Transfer:** Policies trained exclusively in simulation using this curation method demonstrated **zero-shot transfer capabilities** to physical hardware, indicating that the curated data better captures the nuances required for real-world execution.
*   **Teacher-Student Gap Reduction:** By aligning the demonstration quality more closely with the executable logic of the privileged code, the method minimizes the discrepancy between oracle success and learned policy success.

**Why This Matters to Developers and Researchers**
*   **Automation of Data Engineering:** Shifts the burden of manual dataset curation and hyperparameter tuning for imitation learning onto autonomous agents, reducing engineering effort.
*   **High-Fidelity Imitation Learning:** Provides a systematic approach to ensuring that synthetic demonstrations are not just physically valid but pedagogically optimal for the specific policy architecture being trained.
*   **Scalability to Complex VLA Models:** Demonstrates that even advanced Vision-Language-Action models (like SmolVLA and π_{0.5}), which typically require massive, high-quality datasets, can be effectively trained with autonomously curated simulation data.
*   **Real-World Viability:** The zero-shot sim-to-real transfer results suggest that this approach can accelerate the deployment of robotic systems without extensive real-world fine-tuning or data collection.

Source URL: https://huggingface.co/papers/2612.06252