**Overview: What is AmphionLive?**

AmphionLive is an open-source, full-duplex voice interaction agent designed to bridge the gap between human-speed speech and computational processing. It represents a paradigm shift from traditional turn-based voice assistants (which listen only when silent) to a concurrent interaction model where speaking, listening, and tool execution happen simultaneously. The project releases the complete stack, including the **EmiliaDuplex** dataset, the **AmphionLive-1.0** model suite (1.7B, 4B, and 9B parameters), and a live agent harness. Its primary goal is to enable natural, interruptible, and steerable voice conversations where users can provide mid-call corrections, paste code, or issue exact identifiers while the agent processes complex tasks asynchronously.

**Architecture and Methodology: How It Works**

*   **Thinker-Talker Frontend Architecture:**
    *   The system employs a **Thinker-Talker** frontend design. The "Talker" handles the immediate, fast, always-on spoken interface, while the "Thinker" acts as an asynchronous backend Large Language Model (LLM) agent.
    *   **High-Frequency Decision Making:** The frontend makes turn-taking and barge-in (interruption) decisions every **80 milliseconds**. This low-latency loop allows the system to detect when a user is trying to interrupt or correct the agent in real-time.
    *   **Concurrent Execution:** Unlike sequential pipelines, this architecture allows speaking, tool calling, and listening to run concurrently in real time. The backend can continue processing long-running tasks (like code generation or API calls) while the frontend maintains a natural conversational flow with the user.

*   **Model Training and Adaptation:**
    *   **Base Models:** The AmphionLive-1.0 suite is built by adapting public text LLMs into multimodal voice agents.
    *   **Training Efficiency:** It utilizes **lightweight single-node LoRA (Low-Rank Adaptation)** training, making the adaptation process accessible and cost-effective compared to full fine-tuning.
    *   **Input Modality:** The models are trained to handle interleaved inputs, mixing continuous speech with typed or pasted text, including code blocks and precise technical identifiers, which are often difficult for pure speech models to process accurately.

*   **The EmiliaDuplex Dataset:**
    *   **Scale:** Contains **55.8k hours** of generated, multilingual, two-channel dialogue.
    *   **Uniqueness:** It is claimed to be the first public corpus specifically designed for "interaction models with asynchronous delegation." This means the data reflects scenarios where a user is talking *while* the agent is doing something else, a critical component for training full-duplex behavior.

**Performance and Benchmarks**

*   **Benchmark Leadership:** AmphionLive-1.0-9B leads evaluated open full-duplex models on **tool use** capabilities.
*   **Key Metrics:**
    *   **Latency:** Delivers low latency suitable for real-time interaction.
    *   **Naturalness:** Achieves natural turn-taking and barge-in handling, reducing the robotic "wait for me to finish" feel of standard assistants.
*   **Evaluation Suites:** The model has been rigorously tested across:
    *   **Full-Duplex-Bench** (v1.0, v1.5, and v3)
    *   **$\tau$-Voice**
    *   **VoiceBench**
    *   **OpenAudioBench**

**Why It Matters to Developers**

*   **Seamless Integration with Coding Agents:** The agent harness is not a standalone silo; it integrates directly into major developer tools, including **DeepSeek Harness**, **Pi**, **Claude Code**, and **Codex CLI**. This allows developers to use voice to steer long-running coding tasks, review code, or debug applications without stopping the workflow.
*   **Handling Complex Technical Inputs:** By supporting pasted text and code within the voice loop, it solves a major pain point: users no longer need to switch between a keyboard and a microphone to input precise variables, function names, or stack traces. They can speak context and paste the exact code snippet concurrently.
*   **Open-Source Transparency:** Unlike closed-source voice APIs (e.g., some enterprise speech-to-text services), AmphionLive releases the data, models, and code. This allows developers to fine-tune the interaction logic, understand the 80ms decision loop, and adapt the asynchronous delegation patterns to their own specific application needs.
*   **Cost-Effective Deployment:** The reliance on LoRA and single-node training means developers can potentially deploy or fine-tune these capabilities on local hardware or single cloud instances, reducing dependency on expensive, specialized TTS/STT pipelines.

**Key Resources**
*   **GitHub:** https://github.com/AmphionTeam/AmphionLive
*   **Live Demo:** https://amphionlive.github.io
*   **Paper:** https://arxiv.org/abs/2612.13684v1

<<<CURATOR_ITEM_BOUNDARY>>>

**Program2Video: Technical Analysis and Summary**

**Overview**
Program2Video is a novel framework designed to solve the critical lack of precise spatiotemporal control in current AI video generation. While existing methods rely on text or image prompts that leave layout, motion, and timing underspecified, Program2Video introduces a domain-specific language (DSL) known as "visual programs." This approach allows users and Large Language Models (LLMs) to define complex video scenes with high fidelity, treating video generation as a compilation problem rather than a purely probabilistic sampling task.

**Core Mechanism and Architecture**

*   **Visual DSL and Compiler Pipeline:**
    *   **Input:** Users or agents write compact "visual programs" in a custom DSL. These programs explicitly encode heterogeneous factors including object identity, location, motion trajectories, timing, stacking order (z-index), and camera movements.
    *   **Compilation:** A compiler processes the DSL to compute the exact geometry and timing for every entity. This step ensures deterministic execution, providing the "exact ground truth" required for precise control.
    *   **Control Video Generation:** The compiled program is rasterized into a "control video." This intermediate representation serves as a unified vocabulary that can be previewed and edited interactively before the heavy video diffusion model is invoked.
    *   **Unified Control Space:** Unlike previous methods that required separate, hard-to-author inputs for different aspects of video (e.g., separate masks for identity and points for motion), Program2Video compiles all these controls into a single, shared format. This allows for predictable combination and editing via text or an interactive UI.

*   **Model Training and Fine-Tuning:**
    *   **Base Model:** The framework utilizes a pretrained video diffusion transformer, specifically **Wan 2.2**, as the base architecture.
    *   **Training Data:** The model is trained exclusively on motion graphics derived from augmented professional motion-graphics templates. Because these templates have deterministic execution, they provide exact, noise-free labels for geometry and timing.
    *   **Parameter Efficiency:** Instead of full fine-tuning, the system employs **Low-Rank Adapters (LoRA)**. This allows the model to learn the mapping from the Program2Video control space to the video output without destroying the general capabilities of the base diffusion model.

**Why It Matters to Developers and Researchers**

*   **Precise Spatiotemporal Control:** Traditional text-to-video models struggle with specific instructions like "move object A to the left while rotating object B 45 degrees over 2 seconds." Program2Video excels in these scenarios, offering superior geometric and temporal accuracy compared to point tracks, 3D proxies, or standard image prompts.
*   **LLM Agent Compatibility:** By using a text-based DSL, the framework is naturally compatible with LLM agents. Developers can build pipelines where an LLM writes the visual program based on a natural language query, and the compiler translates this into precise visual instructions. This creates a robust "text-to-code-to-video" pipeline.
*   **Reduced Authoring Complexity:** Dense controls like point tracks or 3D proxies are notoriously difficult to author and edit manually when multiple objects interact. The visual program abstraction simplifies this by allowing high-level semantic editing (e.g., changing a variable in the DSL) rather than low-level pixel or coordinate tweaking.
*   **Superior Performance on Complex Tasks:**
    *   **Physics-IQ Verified Benchmark:** The system demonstrates a **+12 point lift** over the base Wan 2.2 model on this benchmark, indicating significant improvements in physical consistency and motion logic.
    *   **Real-World Generalization:** Despite being trained solely on motion graphics (a synthetic/stylized domain), the model generalizes well to realistic video generation and editing tasks, outperforming existing baselines and common input representations.
    *   **Validation:** Performance was confirmed through both quantitative benchmarks (geometric and temporal accuracy) and qualitative evaluation via user studies and VLM (Vision-Language Model) judges.

**Key Metrics and Benchmarks**

*   **Base Model:** Wan 2.2 (Video Diffusion Transformer).
*   **Primary Benchmark:** Physics-IQ Verified.
*   **Key Metric Improvement:** +12 points over the base model on Physics-IQ Verified.
*   **Competitive Advantage:** Outperforms point tracks, 3D proxies, and standard text/image prompts in both geometric accuracy and temporal consistency.
*   **Training Data Domain:** Motion graphics templates (deterministic, high-precision geometry).

**Conclusion**
Program2Video represents a paradigm shift from stochastic prompt engineering to deterministic, code-based video control. By leveraging a DSL and compiler to generate precise control videos, and fine-tuning a powerful diffusion transformer (Wan 2.2) with LoRA, it offers developers a highly controllable, editable, and predictable tool for professional-grade video generation. It is particularly valuable for applications requiring strict adherence to layout, timing, and multi-object interaction.

https://arxiv.org/abs/2612.13678v1

<<<CURATOR_ITEM_BOUNDARY>>>

**Executive Summary: SAE-Based Weight Steering for Vision Language Action Models**

This research introduces a novel interpretability and control framework for Vision Language Action (VLA) models, addressing the critical gap in understanding how these models map multimodal inputs to physical robot actions. Unlike Large Language Models (LLMs) and Vision-Language Models (VLMs), VLA models have historically lacked robust interpretability methods, posing significant safety risks given the direct physical consequences of robotic errors. This work proposes an inference-time steering mechanism that leverages Sparse Autoencoders (SAEs) operating directly on model weights to enhance safety, speed, and task success without requiring additional training data.

**Core Technical Approach and Mechanism**

*   **Weights-Based Sparse Autoencoding (SAE):**
    *   **Distinction from Standard Methods:** Traditional interpretability relies on analyzing activations during forward passes. This method shifts the focus to the **weight vectors** of the neural network itself.
    *   **Polysemanticity Disentanglement:** The SAE is used to decompose entangled (polysemantic) features within the weights. This allows the model to isolate specific latent concepts (e.g., "speed," "caution") that govern specific behavioral aspects.
    *   **Inference-Time Steering:** Once features are disentangled, the system amplifies or suppresses specific weight directions at inference time. This acts as a "steering vector" that modifies the robot's decision-making process without retraining the model.
    *   **Data Efficiency:** This approach bypasses the typical bottleneck of scarce robotics datasets. Since it operates on existing pre-trained weights, it does not require collecting new labeled action data for the specific concept being steered.

**Methodology and Experimental Setup**

*   **Base Model:** **OpenVLA** (a state-of-the-art open-source VLA model).
*   **Benchmark Environment:** **LIBERO-10**, a standard long-horizon robotic manipulation benchmark suite.
*   **Baseline Comparisons:**
    *   Prompt-based steering (modifying text input).
    *   Prior weight-space steering methods (less granular weight adjustments).
    *   **Proposed SAE-Weight Steering:** The new framework introduced in this paper.
*   **Target Concept:** The study specifically tests the controllability of the concept **"fast"** to demonstrate tangible physical impacts (movement speed) rather than just abstract semantic shifts.

**Key Performance Metrics and Results**

*   **Execution Time Reduction:** The SAE-based steering successfully reduces robotic execution time by **0.5 to 1.42 seconds** per task when the "fast" concept is amplified.
*   **Task Success Rate:** At specific steering strengths, the method **improves task success rates** on LIBERO-10. This indicates that steering not only affects speed but can also enhance the robustness of action sequences.
*   **Concept Asymmetry:** The analysis reveals fundamental asymmetries in concept controllability. Some behavioral traits are easier to steer via weight modifications than others, providing crucial insights into the internal structure of VLA models.

**Why This Matters to Developers and AI Researchers**

*   **Safety and Alignment:** Provides a mechanistic tool to enforce safe behaviors (e.g., "move slowly") or optimize performance (e.g., "move quickly") in real-time, addressing the high-stakes nature of physical robot deployment.
*   **Interpretability Gap Closure:** Establishes a viable path for interpreting VLA models, moving beyond "black box" status by identifying which weight directions correspond to which behaviors.
*   **Deployment Flexibility:** Enables fine-grained control over robot policies at inference time without the computational cost and data requirements of fine-tuning. This is particularly valuable in dynamic environments where behavior needs to be adjusted on the fly.
*   **Resource Efficiency:** Offers a solution to the data scarcity problem in robotics by leveraging existing model weights for new behavioral insights.

**Technical Resources**

*   **Code Repository:** Available for reproducibility and experimentation.
*   **Paper Source:** arXiv (cs.AI)

https://arxiv.org/abs/2612.13645v1

<<<CURATOR_ITEM_BOUNDARY>>>

**Article Title:** Training Language Models to Orchestrate Their Own Exploration (LOrE)
**Source:** arXiv (cs.AI)

### **Executive Summary**
This article introduces **LOrE (Learning to Orchestrate Exploration)**, a novel two-stage training procedure designed to solve the "exploration contraction" problem in Large Language Models (LLMs). While traditional Chain-of-Thought (CoT) reasoning suffers from diminishing returns as sequence length increases—specifically by reprocessing previously tried solutions rather than exploring new ones—LOrE trains dedicated 9B and 27B parameter orchestrator models to effectively manage multi-agent workflows. By combining synthetic mid-training with multi-turn reinforcement learning (RL) that includes an explicit exploration bonus, LOrE enables sustained performance improvements as test-time compute scales beyond **1 million tokens** on complex benchmarks in computer science, mathematics, and natural sciences.

### **1. WHAT is LOrE?**
LOrE is a specialized orchestration framework for multi-agent LLM systems. Unlike standard single-agent CoT approaches that generate a linear sequence of reasoning steps, LOrE decouples the *decision-making process* (orchestration) from the *execution process* (problem-solving agents).

*   **Core Function:** It trains an "Orchestrator" LLM to explicitly decide which problem-solving directions to explore and delegate these tasks to separate, parallel execution agents.
*   **Target Problem:** It addresses **"Exploration Contraction,"** a phenomenon where, in long CoT sequences, models increasingly spend compute refining or repeating approaches already attempted earlier in the sequence, rather than diverging into new solution paths.
*   **Key Differentiator:** Existing LLMs, even when scaled up, fail at effective orchestration due to specific behavioral pathologies. LOrE explicitly corrects these behaviors through targeted training.

### **2. HOW does it work?**
The LOrE methodology consists of a two-stage training pipeline designed to instill effective orchestration behaviors in the model:

*   **Stage 1: Synthetic Mid-Training**
    *   The base model is mid-trained on **synthetic rollouts**.
    *   These rollouts are specifically designed to demonstrate and reinforce effective orchestration patterns, teaching the model to distinguish between "executing a task" and "planning the exploration strategy."
    *   This stage aims to correct inherent LLM biases, such as:
        *   Spending excessive compute solving problems directly instead of delegating.
        *   Proposing redundant exploration directions.
        *   Terminating exploration prematurely.

*   **Stage 2: Multi-Turn Reinforcement Learning (RL)**
    *   The orchestrator is further optimized using **multi-turn RL**.
    *   **Reward Structure:** The reward function is a composite of two signals:
        1.  **Downstream Task Rewards:** Standard accuracy or success metrics on the final answer.
        2.  **Exploration Bonus:** A specific reward signal that incentivizes the orchestrator to propose diverse and non-redundant exploration directions.
    *   This ensures the model learns to balance immediate solution quality with long-term strategic breadth.

*   **Architecture & Scale:**
    *   The system utilizes **9B and 27B parameter models** as orchestrators.
    *   The framework supports scaling test-time compute to **>1 million tokens**, a significant increase over typical short-CoT implementations.

### **3. WHY does it matter to developers and researchers?**

*   **Breaks the Scaling Ceiling of Single-Agent CoT:**
    *   Traditional CoT reasoning shows diminishing returns as sequence length grows. LOrE demonstrates that multi-agent orchestration, when properly trained, continues to yield performance gains even as compute scales into the multi-million token range.
    *   This is critical for "research-level" problems in **computer science, mathematics, and natural sciences** where brute-force single-path reasoning fails.

*   **Solves the "Lazy Orchestrator" Problem:**
    *   Developers have historically found that general-purpose LLMs are poor orchestrators. They tend to "do it all" themselves, leading to redundant work and premature stopping. LOrE provides a proven methodology to train models to *actually* orchestrate, rather than just generate text.

*   **Efficient Use of Test-Time Compute:**
    *   By enforcing broader exploration, LOrE ensures that increased compute is spent on *new* ideas rather than *refining* old ones. This improves the cost-effectiveness of scaling inference budgets for complex tasks.

*   **Actionable Training Blueprint:**
    *   The paper provides a concrete recipe: **Synthetic Mid-training + Multi-turn RL with Exploration Bonus**. This is a reproducible framework for teams building agentic systems who want to improve their orchestration layers without relying solely on model scaling.

*   **Evidence of Pathology Persistence:**
    *   The study highlights that existing orchestration failures do *not* resolve with larger model sizes. This counters the assumption that "bigger models automatically make better orchestrators," validating the need for targeted training like LOrE.

### **Key Metrics & Benchmarks**
*   **Model Sizes:** 9B and 27B parameter orchestrators.
*   **Compute Scale:** Performance sustained and improved at **>1 million tokens** of test-time compute.
*   **Benchmarks:** Research-level tasks in **Computer Science, Mathematics, and Natural Sciences**.
*   **Outcome:** Multi-agent orchestration with LOrE-trained models outperforms simple CoT baselines, whereas standard LLM orchestration (without LOrE training) yields only minor improvements.

### **Conclusion**
LOrE represents a shift from passive scaling of single-agent reasoning to active, trained orchestration of multi-agent exploration. By explicitly addressing the behavioral flaws of existing LLMs in the orchestration role, it unlocks the full potential of scaling test-time compute for complex, open-ended research problems.

**URL:** https://arxiv.org/abs/2612.13552v1

<<<CURATOR_ITEM_BOUNDARY>>>

**Overview: Game-Anything (HKUDS)**

**What It Is**
Game-Anything is an open-source framework developed by HKUDS (HKU Data Science Lab) that leverages Large Language Models (LLMs) and reinforcement learning to automate the process of game design and AI player training. The project embodies the philosophy "Play Games. Learn Anything," positioning video games as dynamic, interactive environments for AI agents to acquire complex reasoning, planning, and decision-making skills that are difficult to replicate in static text-based benchmarks.

**How It Works: Technical Architecture & Mechanism**
The system operates through a multi-agent collaborative framework that decomposes game creation into specialized tasks:

*   **Multi-Agent Code Generation:** Instead of a single LLM generating the entire game, Game-Anything utilizes a pipeline of specialized agents. These include:
    *   **Requirement Agent:** Translates high-level human ideas into specific technical constraints.
    *   **Code Agent:** Generates the actual Python/Pygame code for the game environment based on the requirements.
    *   **Test Agent:** Automatically executes the code, identifies bugs or logical inconsistencies, and feeds error logs back to the Code Agent for iterative refinement.
    *   **Play Agent:** An AI agent that interacts with the generated game environment to validate that the game is playable and solvable.
*   **Reinforcement Learning (RL) Integration:** The framework supports the training of AI agents within these generated environments. By using games as a "sandbox," agents can learn spatial reasoning, resource management, and strategy through trial-and-error (PPO/DQN algorithms are commonly supported in such pipelines), which helps bridge the gap between symbolic AI and embodied intelligence.
*   **Automatic Verification Loop:** The system implements a closed-loop feedback mechanism where the Test Agent runs unit tests and the Play Agent simulates user interaction. If the game fails to start or the AI cannot win/complete a task, the system automatically triggers code correction without human intervention.

**Why It Matters to Developers**
*   **Accelerated Prototyping:** Developers can generate functional, bug-free game environments from natural language prompts in minutes, significantly reducing the boilerplate code required to test AI algorithms.
*   **Benchmarking AI Reasoning:** Provides a dynamic, non-static benchmark suite. Unlike static datasets (which AI can memorize), games require real-time state tracking and strategic planning, offering a more robust evaluation of LLM and RL agent capabilities.
*   **Open-Source Extensibility:** As an open-source tool, it allows developers to extend the agent frameworks to create new types of interactive environments (e.g., strategy, puzzle, or simulation games) to test specific cognitive abilities of AI models.
*   **Reduced Manual Testing Burden:** The automated Test and Play agents reduce the need for manual QA when iterating on AI-driven game logic or environment generation.

**Key Use Cases**
*   Generating custom game environments to train RL agents for robotic navigation or resource allocation.
*   Evaluating the logical reasoning capabilities of LLMs by having them solve puzzles within the generated games.
*   Rapid prototyping of educational games for AI research experiments.

https://github.com/HKUDS/Game-Anything

<<<CURATOR_ITEM_BOUNDARY>>>

**Executive Summary: QScientist – Autonomous Optimization of LLM Quantization**

**Overview and Context**
QScientist is the first fully automated agentic framework designed to discover novel, deployment-specific quantization recipes for Large Language Model (LLM) serving. While traditional quantization approaches rely on human experts to propose a single method intended to be universally superior across all hardware-model combinations, QScientist acknowledges that end-to-end benefits are highly deployment-dependent. By eliminating the "one-size-fits-all" assumption, this tool enables practitioners to automatically obtain quantization schemes tailored to specific GPU architectures and model configurations without manual co-design.

**Methodology and Mechanism**
*   **Agentic Discovery Loop:** Unlike static quantization algorithms, QScientist operates as an autonomous agent that iteratively explores the space of quantization methods. It does not rely on pre-defined heuristics but rather discovers strategies that optimize for the specific constraints of the target deployment.
*   **Kernel Co-Design:** A critical technical differentiator is the framework's ability to co-design quantization with underlying GPU kernels. It specifically targets native hardware primitives to maximize efficiency, ensuring that the quantized math is executed with optimal low-level performance on the specific hardware.
*   **Pareto Frontier Optimization:** The agent searches for solutions that surpass the Pareto frontier of State-of-the-Art (SoTA) quantization methods. This means it optimizes for the best possible trade-off between downstream task accuracy and inference speed/memory usage, rather than just minimizing model size or maximizing speed in isolation.

**Key Technical Metrics and Benchmarks**
In a controlled 4-hour exploration period, QScientist demonstrated significant performance gains over established SoTA methods while maintaining matching downstream accuracy:
*   **NVIDIA RTX PRO 6000:** Discovered quantization schemes that outperformed **MACaQ** (a known high-performance quantization method) by **1.26x**.
*   **NVIDIA H200 (served with vLLM):** Discovered schemes that outperformed **NVFP4** (NVIDIA’s native 4-bit floating-point format) by **1.23x**.
*   **Novelty:** The system consistently identified quantization strategies that were genuinely novel, distinct from existing human-proposed methods, across diverse GPU-model pairs.

**Impact on Developers and Infrastructure**
*   **Elimination of Manual Co-Design:** Developers no longer need to spend significant engineering resources manually tuning quantization kernels for each new hardware release or model architecture. QScientist automates this complex co-design process.
*   **Deployment-Specific Gains:** By tailoring quantization to the specific deployment context (e.g., specific GPU memory hierarchy and compute units), developers can achieve higher throughput or lower latency than generic SoTA methods provide.
*   **Autonomous Infrastructure Optimization:** This work highlights the potential of Recursive Self-Intelligence (RSI) and autonomous agents to optimize critical infrastructure components. It suggests a future where AI agents not only generate content but also autonomously optimize the serving infrastructure that delivers that content, reducing the dependency on generic solutions that often leave performance on the table.

**Conclusion**
QScientist represents a paradigm shift from static, human-designed quantization protocols to dynamic, agent-driven discovery. By leveraging autonomous exploration and hardware-aware kernel co-design, it provides a scalable pathway to optimizing LLM serving efficiency for specific deployment environments.

https://huggingface.co/papers/2612.12957