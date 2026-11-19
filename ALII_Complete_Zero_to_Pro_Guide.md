# Ambient Light Intensity Indicator (ALII)
# The Definitive "Zero-to-Hero" (Noob-to-Pro) Engineering Treatise

---

## Document Overview
This document is a comprehensive, deep-dive engineering reference manual for the **Ambient Light Intensity Indicator (ALII)** mixed-signal Digital Signal Processing (DSP) hardware project. 

It is designed to take a reader with zero prior knowledge and explain:
1. **The Fundamental Physics and Hardware Atoms:** What clocks, flip-flops, shift registers, full adders, counters, op-amps, and comparators actually do at the transistor and silicon level.
2. **The DSP Core Concepts:** What a moving average is, what a sliding window is, how recursive summation works, why point-sampling causes catastrophic aliasing, and why an exact 256-sample Cascaded Integrator-Comb (CIC) filter was chosen over simpler 16-sample or single-stage architectures.
3. **The Complete 5-Stage Hardware Architecture:** Step-by-step, wire-by-wire mechanics of every single resistor, capacitor, and logic gate.
4. **The Real-World Engineering Journey:** Every hidden hardware pitfall, bug, and design tradeoff discovered and solved during development.
5. **The Viva Voce Defense Masterclass:** 20 exhaustive academic and practical questions with rigorous answers tailored for Dr. Logee.

---

# PART I: FUNDAMENTAL HARDWARE BUILDING BLOCKS

Before understanding the complete system, we must understand the fundamental electronic "atoms" from which it is constructed.

---

## 1. The Clock: The Heartbeat of Digital Time

### 1.1 What is a Clock Signal?
In an analog circuit, voltages change continuously and smoothly. In a digital synchronous system, however, circuits cannot be allowed to change state randomly whenever they feel like it; otherwise, signals arriving at slightly different times due to wire propagation delays would cause chaos (called **race conditions** or **glitches**).

A **clock signal** is a periodic, repetitive square wave that acts as the universal conductor or conductor's baton for the entire circuit. It alternates between two voltage levels:
- **Logic LOW ($0\text{ V}$ or $\text{GND}$)**
- **Logic HIGH ($+5\text{ V}$ or $V_{CC}$)**

```
Voltage
  ^
5V│      ┌──────┐      ┌──────┐      ┌──────┐
  │      │      │      │      │      │      │
0V└──────┘      └──────┘      └──────┘      └───────► Time
         ▲      ▲
         │      │
   Rising Edge  Falling Edge
         │◄──── Period T ────►│
```

### 1.2 Key Clock Metrics
- **Period ($T$):** The time (in seconds or milliseconds) taken to complete one full cycle (one HIGH pulse + one LOW pulse).
- **Frequency ($f$):** How many cycles occur per second:
  $$f = \frac{1}{T} \quad (\text{measured in Hertz, Hz})$$
- **Duty Cycle:** The percentage of time the signal is HIGH during one period:
  $$\text{Duty Cycle} = \frac{t_{HIGH}}{t_{HIGH} + t_{LOW}} \times 100\%$$

### 1.3 Edges: Rising vs. Falling
In modern digital logic, actions do not happen throughout the duration of a HIGH voltage. Instead, actions happen **at the exact instantaneous transition** between states:
- **Rising Edge (Positive Edge, $\uparrow$):** The exact nanosecond the voltage shoots up from $0\text{ V}$ to $5\text{ V}$.
- **Falling Edge (Negative Edge, $\downarrow$):** The exact nanosecond the voltage drops from $5\text{ V}$ to $0\text{ V}$.

By triggering hardware only on instantaneous clock edges, all chips in a digital system take their measurements at the exact same instant, completely eliminating timing ambiguity.

### 1.4 How the NE555 Generates a Clock (Astable Multivibrator)
We use the classic `NE555` timer IC to create our system clocks. It works by charging and discharging an external capacitor ($C$) through resistors ($R_A$ and $R_B$):
1. **Charging Phase:** Current flows from $+5\text{ V}$ through $R_A + R_B$ into capacitor $C$. The capacitor voltage rises smoothly. While charging, the 555 output (Pin 3) is **HIGH**.
2. **Threshold Trip:** When the capacitor voltage reaches $\frac{2}{3}V_{CC}$ ($3.33\text{ V}$), an internal comparator trips an internal flip-flop. Pin 7 (Discharge) turns ON, grounding the junction between $R_A$ and $R_B$.
3. **Discharging Phase:** Capacitor $C$ discharges through $R_B$ into Pin 7. The voltage falls. While discharging, the 555 output (Pin 3) is **LOW**.
4. **Trigger Trip:** When the voltage drops to $\frac{1}{3}V_{CC}$ ($1.67\text{ V}$), a second internal comparator trips, turning OFF the discharge pin. The cycle repeats forever.

#### Mathematical Formulas for the 555 Astable Clock:
$$t_{HIGH} = 0.693 \cdot (R_A + R_B) \cdot C$$
$$t_{LOW} = 0.693 \cdot R_B \cdot C$$
$$\text{Total Period } T = t_{HIGH} + t_{LOW} = 0.693 \cdot (R_A + 2R_B) \cdot C$$

By replacing $R_B$ with a fixed resistor plus a variable potentiometer ($RV$), turning the knob changes $R_B$, which directly changes the clock period $T$, giving us adjustable timing!

---

## 2. The D Flip-Flop: The Atom of Digital Memory

### 2.1 The Need for Memory
Logic gates (AND, OR, NOT) have no memory. If you feed $1$ and $1$ into an AND gate, the output is $1$. The moment you change an input to $0$, the output instantly becomes $0$. It cannot remember what happened one millisecond ago.
To build registers, delay lines, and averaging filters, we need a circuit that can **remember** a binary bit ($0$ or $1$) indefinitely until told to change. That circuit is the **Flip-Flop**.

### 2.2 Inside the D Flip-Flop (`74LS74`)
The D ("Data" or "Delay") Flip-Flop has four primary pins:
- **$D$ (Data Input):** The bit value ($0$ or $1$) you want to store.
- **$CLK$ (Clock Input):** The command trigger.
- **$Q$ (Data Output):** The currently stored bit.
- **$\overline{Q}$ (Inverted Output):** The opposite of $Q$.

```
         ┌──────────────┐
  D ────►│ D          Q ├───► Q (Stored bit)
         │              │
CLK ────►│ >          _ │
         │            Q ├───► Q_bar (Inverted)
         │              │
PREn ───►│ PRE      CLR ◄─── CLRn
         └──────────────┘
```

#### How it operates:
- Whatever logic level ($0$ or $1$) is present at pin $D$ is **completely ignored** while the clock is steady.
- At the exact instantaneous **rising edge** of the clock ($\uparrow$), the flip-flop opens a tiny internal electronic gate for a fraction of a nanosecond, captures the voltage on $D$, latches it into internal cross-coupled transistors, and presents it on pin $Q$.
- Even if $D$ changes wildly afterwards, $Q$ remains rock-solid until the *next* rising clock edge arrives.

### 2.3 Asynchronous Inputs: Preset ($PRE$) and Clear ($CLR$)
Standard flip-flops include two special active-low override pins:
- **$\overline{CLR}$ (Clear, Active-Low):** Bringing this pin LOW ($0\text{ V}$) forces $Q = 0$ **immediately**, without waiting for a clock edge!
- **$\overline{PRE}$ (Preset, Active-Low):** Bringing this pin LOW ($0\text{ V}$) forces $Q = 1$ **immediately**, without waiting for a clock edge!
- In normal operation, both $\overline{CLR}$ and $\overline{PRE}$ must be tied to $+5\text{ V}$ (Logic HIGH) so they remain inactive.

*Significance in our project:* We use the $\overline{PRE}$ pin on specific flip-flops during Power-On Reset to load $+8$ into adders for mathematical half-LSB rounding!

### 2.4 Setup Time ($t_{su}$) and Hold Time ($t_h$)
A flip-flop is not magic; it is made of physical silicon transistors.
- **Setup Time ($t_{su}$):** The data on $D$ must be stable and unchanging for a few nanoseconds *before* the clock edge strikes.
- **Hold Time ($t_h$):** The data on $D$ must remain stable for a few nanoseconds *after* the clock edge strikes.
If $D$ changes at the exact same instant the clock strikes, the flip-flop enters **Metastability**—its output oscillates wildly between $0$ and $5\text{ V}$ for a short period before settling into a random state. This is why we carefully gate clocks on falling edges when data changes on rising edges.

---

## 3. The Shift Register (`74HC595`): The Digital Conveyor Belt

### 3.1 What is a Shift Register?
Imagine a line of people passing buckets of water down a chain. Each person holds one bucket. When the whistle blows, everyone passes their bucket to the person on their right, and the first person takes a new bucket from the well.
That is a **Shift Register**.

```
Input Bit ──► [ Flip-Flop 1 ] ──► [ Flip-Flop 2 ] ──► [ Flip-Flop 3 ] ──► Output Bit
                     ▲                   ▲                   ▲
                     └───────────────────┴───────────────────┘
                                   Clock Pulse
```

A shift register is simply a cascade of $N$ flip-flops connected in series: the $Q$ output of flip-flop 1 connects directly to the $D$ input of flip-flop 2, the $Q$ of flip-flop 2 connects to the $D$ of flip-flop 3, and so on. They all share the same clock line.

### 3.2 The Shift Operation ($z^{-1}$ Delay)
Every time a clock edge strikes:
- Flip-flop 1 stores the new incoming external bit ($X_{new}$).
- Flip-flop 2 receives what flip-flop 1 was holding ($X_{new-1}$).
- Flip-flop 3 receives what flip-flop 2 was holding ($X_{new-2}$).
- Flip-flop $N$ outputs the value that entered the chain exactly $N$ clock cycles ago ($X_{old}$).

In Digital Signal Processing terminology, delaying a sample by one clock cycle is represented mathematically by the operator **$z^{-1}$**.
A shift register with $N$ stages is a pure hardware implementation of a **$z^{-N}$ delay line**!

### 3.3 The `74HC595` High-Speed CMOS Shift Register
The `74HC595` is an 8-stage serial-in, serial/parallel-out shift register.
- Pin 14 ($SER$): Serial data input.
- Pin 11 ($SRCLK$): Shift register clock. Each pulse shifts the internal 8 bits by one step.
- Pin 9 ($QH'$): Serial output from stage 8. 
By connecting Pin 9 ($QH'$) of the first `74HC595` into Pin 14 ($SER$) of a second `74HC595`, they chain together to create a 16-stage shift register!

---

## 4. Binary Full Adders (`74LS83`): Computing with Logic Gates

### 4.1 How Does Silicon Add Numbers?
Computers add numbers using binary arithmetic (Base 2: only $0$ and $1$).
- $0 + 0 = 0$
- $0 + 1 = 1$
- $1 + 0 = 1$
- $1 + 1 = 10_2$ ($0$ with a carry-out of $1$)
- $1 + 1 + 1 (\text{carry-in}) = 11_2$ ($1$ with a carry-out of $1$)

A **Full Adder** is a circuit built from XOR, AND, and OR gates that takes three 1-bit inputs:
- $A$ (Bit from first number)
- $B$ (Bit from second number)
- $C_{in}$ (Carry bit from the previous lower digit)
And produces two outputs:
- $S$ (Sum bit) $= A \oplus B \oplus C_{in}$
- $C_{out}$ (Carry-out bit) $= (A \cdot B) + (C_{in} \cdot (A \oplus B))$

```
         ┌───────────────┐
  A ────►│               ├───► Sum S
  B ────►│  Full Adder   │
Cin ────►│               ├───► Cout (to next bit)
         └───────────────┘
```

### 4.2 The 4-Bit Binary Full Adder (`74LS83`)
The `74LS83` packages four full adders inside a single 16-pin chip. It takes two 4-bit binary numbers ($A_4 A_3 A_2 A_1$ and $B_4 B_3 B_2 B_1$) plus an initial carry-in ($C_0$), and computes their 4-bit sum ($S_4 S_3 S_2 S_1$) and final carry-out ($C_4$).
By connecting the $C_4$ carry-out of one `74LS83` to the $C_0$ carry-in of a second `74LS83`, we instantly create an **8-bit Adder** capable of adding numbers from $0$ to $255$!

### 4.3 Subtraction Using Two's Complement ($A - B = A + \overline{B} + 1$)
Digital hardware does not need separate "subtractor" ICs. We can perform mathematical subtraction using standard adders through the magic of **Two's Complement arithmetic**.

To subtract $B$ from $A$ ($A - B$):
1. **Invert every bit of $B$** (bitwise NOT: change $0 \rightarrow 1$ and $1 \rightarrow 0$). This is represented as $\overline{B}$ (One's Complement).
2. **Add $1$ to the inverted value**:
   $$-B = \overline{B} + 1 \quad (\text{Two's Complement})$$
3. **Add the result to $A$**:
   $$A - B = A + \overline{B} + 1$$

#### The Brilliant Hardware Trick:
Look at the `74LS83` adder. It has a carry-in pin ($C_0$).
To subtract $X_{old}$ from $X_{new}$:
1. We pass the bits of $X_{old}$ through `74LS04` NOT inverters to create $\overline{X_{old}}$.
2. We connect these inverted bits to input $B$ of the adder.
3. We connect $X_{new}$ to input $A$.
4. We permanently connect the carry-in pin **$C_0$ to $+5\text{ V}$ (Logic 1)**!
The adder automatically adds the $+1$! In one single clock tick, the adder outputs $X_{new} - X_{old}$ with zero extra subtraction hardware!

---

## 5. Binary Counters (`74LS161`): Synchronous Dividers and Time Trackers

A counter is a chain of flip-flops configured to count upwards in binary on every clock pulse:
- Pulse 0: `0000` (Decimal 0)
- Pulse 1: `0001` (Decimal 1)
- Pulse 2: `0010` (Decimal 2)
- ...
- Pulse 15: `1111` (Decimal 15)
- Pulse 16: Rolls over to `0000` and emits a **Ripple Carry Output ($RCO = 1$)**.

### 5.1 Frequency Division
Because a 4-bit counter takes 16 clock pulses to roll over once, the $QD$ pin (MSB) toggles at $\frac{1}{16}\text{th}$ the frequency of the input clock! A counter is therefore a **digital frequency prescaler**. If you feed $160\text{ Hz}$ into a `74LS161`, the output is a pristine $10\text{ Hz}$ square wave.

### 5.2 Synchronous Cascading
In the `74LS161`, all four internal flip-flops share the same clock pin, switching at the exact same instant (synchronous).
It features two enable pins: $ENP$ (Enable Parallel) and $ENT$ (Enable Trickle).
By connecting the $RCO$ pin of counter 1 to the $ENT$ pin of counter 2, counter 2 increments only when counter 1 hits 15. This allows cascading counters to count to $16, 256, 4096,$ or $65536$ ticks with zero timing skew!

---

## 6. Op-Amps and Comparators: Translating Analog Reality into Decisions

### 6.1 The Operational Amplifier (`LM358`)
An op-amp is an ultra-high-gain DC-coupled voltage amplifier with two inputs:
- Non-inverting input ($V_+$)
- Inverting input ($V_-$)
And one output ($V_{out}$).
Its behavior is governed by the fundamental equation:
$$V_{out} = A_{OL} \cdot (V_+ - V_-)$$
Where open-loop gain $A_{OL} \approx 100,000$.

#### The Golden Rules of Negative Feedback:
When output $V_{out}$ is fed back to the inverting input ($V_-$):
1. **$V_+ = V_-$ (Virtual Short):** The op-amp output will do whatever voltage is necessary to force the two input pins to be identical.
2. **Zero Input Current:** The inputs have ultra-high impedance ($> 1\text{ M}\Omega$); virtually zero current flows into $V_+$ or $V_-$.

#### The Unity-Gain Buffer (Voltage Follower):
By directly wiring $V_{out}$ to $V_-$, we get $V_{out} = V_+$.
*Why use it if the voltage doesn't change?*
Because the input draws zero current (infinite impedance), while the output can deliver up to $20\text{ mA}$ of current (zero impedance). It acts as an electronic "isolation shield" that prevents subsequent circuit stages from loading down previous stages!

### 6.2 The Comparator (`LM339`): Making 1-Bit Decisions
An operational amplifier is designed to be stable with negative feedback. A **comparator**, however, is designed to operate in open loop to make pure digital decisions:
- If $V_+ > V_-$, Output switches **HIGH**.
- If $V_+ < V_-$, Output switches **LOW**.

The `LM339` is an **Open-Collector** comparator. Its internal output transistor has an open collector tied to ground.
- When $V_+ < V_-$, the internal transistor turns ON, shorting the output pin to $\text{GND}$ ($0\text{ V}$).
- When $V_+ > V_-$, the internal transistor turns OFF completely (floating high-impedance).
Therefore, an external **Pull-Up Resistor** ($3.3\text{ k}\Omega$ to $+5\text{ V}$) is required to pull the wire up to $+5\text{ V}$ when the transistor turns off.

---

# PART II: DSP CONCEPTS FOR HUMAN BEINGS

Now that we understand the hardware atoms, let us step back and explore the mathematical and architectural core of Digital Signal Processing.

---

## 7. What is a Moving Average Filter?

### 7.1 The Problem: Noise vs. Truth
Imagine you are measuring outdoor temperature. 
- True temperature at 12:00 PM: $30^\circ\text{C}$.
- But a sudden gust of wind blows over the sensor, dropping it to $28^\circ\text{C}$ for 1 second.
- A hot engine from a passing car blows exhaust, spiking it to $33^\circ\text{C}$ for 1 second.
If your digital system takes a single snapshot, it might read $33^\circ\text{C}$ and sound an overheating alarm.
The high-frequency fluctuations are **noise**. The underlying smooth trend is the **true signal**.

### 7.2 The Moving Average (FIR Filter)
The simplest, most intuitive way to eliminate random noise is to calculate the **arithmetic mean** of the most recent $N$ samples:
$$\bar{x}[n] = \frac{1}{N} \sum_{k=0}^{N-1} x[n-k] = \frac{x[n] + x[n-1] + x[n-2] + \dots + x[n-(N-1)]}{N}$$

```
Sample Stream:  ...  3   4   2   5   6   1   4   ...
                     ▲               ▲
                     └─ Window of 4 ─┘
                     Mean = (3+4+2+5)/4 = 3.5

Next Clock:     ...  3   4   2   5   6   1   4   ...
                         ▲               ▲
                         └─ Window of 4 ─┘
                         Mean = (4+2+5+6)/4 = 4.25
```

As new samples arrive, the window "slides" forward in time: the newest sample enters the calculation, and the oldest sample falls off the cliff. This is a **Sliding Window Moving Average Filter**.

---

## 8. How a Sliding Window Actually Works in Hardware

### 8.1 The Naive Approach: Direct Summation (O(N) Complexity)
Suppose $N = 16$.
To compute the moving average directly on every clock cycle:
1. Store the 16 samples in 16 registers.
2. Feed all 16 numbers into an adder tree:
   Add 1+2, Add 3+4, Add 5+6... then add their sums, then add those sums...
3. This requires $N - 1 = 15$ separate adder circuits!
If $N = 256$, direct summation requires **255 adders**! That would require over 60 adder chips—completely unbuildable on breadboards.

### 8.2 The Genius Approach: Recursive Moving Average (O(1) Complexity)
Consider this: when the sliding window moves from step $n-1$ to step $n$, what actually changes in the sum?
- 15 of the samples inside the window are **exactly the same**!
- Only two things happened:
  1. The newest sample ($X_{new}$) entered the window.
  2. The oldest sample ($X_{old}$) left the window.

Therefore, the new sum $S[n]$ is simply the previous sum $S[n-1]$ plus the new sample, minus the old sample!
$$S[n] = S[n-1] + X_{new}[n] - X_{old}[n-N]$$

#### Look at the hardware miracle:
To maintain a moving average of ANY size ($N = 16, 64, 256,$ or even $1,000,000$):
- You do **NOT** need 255 adders!
- You only need **ONE subtractor** ($X_{new} - X_{old}$) and **ONE adder** ($S_{old} + \Delta$)!
The computational complexity drops from $O(N)$ to $O(1)$. This is the foundation of the **CIC (Cascaded Integrator-Comb) Filter**!

---

## 9. Why 256 Samples? The Point-Sampling Aliasing Trap!

This is the single most critical DSP question in the entire project: **Why did we choose $N = 256$ samples instead of a simple 16-sample or 64-sample filter?**

### 9.1 The Long Window Requirement
Feature 4 states: The moving average window must cover a time span adjustable between:
$$T_{avg} \in [300\text{ s}, 900\text{ s}] \quad (5\text{ to } 15\text{ minutes})$$

### 9.2 The "Why Not Just 16 Samples?" Trap (Point-Sampling Disaster)
Suppose we decided: *"Let's keep the hardware small. Let's just use a 16-sample moving average ($N = 16$)!"*

Calculate what the sampling interval $T_s$ must be when $T_{avg} = 900\text{ seconds}$:
$$T_s = \frac{T_{avg}}{N} = \frac{900\text{ seconds}}{16} = \mathbf{56.25\text{ seconds!}}$$

#### Think about what that means in reality:
- Your digital circuit takes a snapshot of light **only once every 56.25 seconds**!
- For $56.24$ seconds between samples, your circuit is completely blind, deaf, and asleep.
- **The Catastrophe:** Suppose a dense storm cloud rolls over the building for $45\text{ seconds}$, plunging the area into darkness, and then clears up.
  - If the cloud arrives at second 5 and leaves at second 50:
  - Your system took a sample at second 0 (Bright).
  - Your system was blind for 56 seconds.
  - Your system takes its next sample at second 56.25 (Bright again).
  - **The filter completely missed the entire 45-second storm!**
- Conversely, if a car parks in front of the sensor with headlights on for 50 seconds and drives away just as the sample is taken, the system registers the spike and remembers it for the next 15 minutes!

This fatal DSP defect is called **Point-Sampling Aliasing**. An instantaneous point measurement taken once a minute is not representative of what happened over that minute.

### 9.3 Why Not 256 Samples Directly in a Single Shift Register?
To eliminate blind spots, we must sample much faster—say, once every $3.5\text{ seconds}$ ($900\text{ s} / 256 \approx 3.5\text{ s}$).
At $N = 256$ samples:
- Every 3.5 seconds, a sample is taken.
- No transient event lasting more than 3 seconds can slip past unseen!

*The hardware barrier:*
Each sample is 3 bits wide ($X_2, X_1, X_0$).
A 256-stage delay line storing 3-bit samples requires:
$$256 \text{ stages} \times 3 \text{ bits} = 768 \text{ flip-flops!}$$
Since an 8-bit shift register (`74HC595`) holds only 8 bits:
$$\frac{768 \text{ bits}}{8 \text{ bits/IC}} = \mathbf{96 \text{ Shift Register ICs!}}$$
You would need 96 chips just to store the delay line. It would occupy an entire desk of breadboards and draw $3\text{ Amps}$ of current.

### 9.4 The Genius Solution: Two-Stage Cascaded CIC Decimation ($16 \times 16 = 256$)
How do we get the mathematical perfection of 256 continuous samples without needing 96 chips?
We split the problem across two multirate stages:

```
[ Incoming Light ] 
       │
       ▼ (Fast sampling: once every 3.5 s)
┌────────────────────────────────────────┐
│ STAGE 4A: 16-Sample Block Integrator   │
│ Averages 16 fast sub-samples into one  │
│ sub-window block average.              │
└──────────────────┬─────────────────────┘
                   │
                   ▼ (Sub-window average: once every 56 s)
┌────────────────────────────────────────┐
│ STAGE 4B: 16-Block Recursive Moving Avg│
│ A sliding window of the last 16 block  │
│ averages (6x 74HC595 shift registers). │
└──────────────────┬─────────────────────┘
                   ▼
         Display 2 (Live Average)
```

1. **Stage 4A (Fast Block Accumulator):**
   - Samples light rapidly (every $T_{avg}/256 \approx 1.17\text{ s to } 3.51\text{ s}$).
   - Accumulates 16 consecutive samples in an adder (`74LS83`) and register (`74LS273`).
   - Divides by 16 by bit-shifting (dropping the lower 4 bits).
   - **Result:** Zero blind spots! Every second of light is integrated into the sub-average.
2. **Stage 4B (Sliding Recursive Moving Average):**
   - Stores the last 16 sub-averages in a 16-stage shift register.
   - Requires only **six** `74HC595` ICs (3 bits $\times$ 16 stages $= 48$ bits $= 6$ chips)!
   - Uses the recursive equation $S_{new} = S_{old} + X_{new} - X_{old}$ to update Display 2.

#### The Mathematical Equivalence:
$$\text{Total Window Span} = 16 \text{ samples/block} \times 16 \text{ blocks} = \mathbf{256 \text{ Continuous Samples!}}$$
We achieved the noise rejection and anti-aliasing of a 256-sample filter using only **12 ICs total** instead of 96!

---

## 10. FIR vs. IIR: Why Our CIC Destroys the "Steady-State Kalman" Myth

A competing team proposed replacing the moving average with a **"3-bit Steady-State Kalman Filter"** using a fixed gain $K = 1/8$:
$$\hat{x}[n] = \hat{x}[n-1] + \frac{1}{8}(z[n] - \hat{x}[n-1]) = \frac{7}{8}\hat{x}[n-1] + \frac{1}{8}z[n]$$

In your viva, Dr. Logee will test whether you understand the deep DSP distinction between these two filters. Here is the mathematical truth:

### 10.1 It is NOT a Kalman Filter!
A true Kalman Filter is a dynamic state-estimator that requires:
1. A state-transition matrix ($F$) and measurement matrix ($H$).
2. A dynamic measurement noise covariance ($R$) and process noise covariance ($Q$).
3. **Continuous algebraic update of the Error Covariance Matrix ($P_k$)**:
   $$K_k = P_{k|k-1} H^T (H P_{k|k-1} H^T + R)^{-1}$$
   $$P_{k|k} = (I - K_k H) P_{k|k-1}$$
In discrete logic without microprocessors, computing $P_k$ requires division and matrix multiplication, which is impossible on gate ICs.
Setting $K = 1/8$ as a fixed constant strips away the Kalman algorithm entirely. 
**Mathematically, it is simply a First-Order Infinite Impulse Response (IIR) Low-Pass Filter, also known as an Exponentially Weighted Moving Average (EWMA) or $\alpha$-filter ($\alpha = 0.125$)!**

### 10.2 The Infinite Exponential Tail Problem
- **Our Moving Average (FIR Filter):** Has a **Finite Impulse Response**. Its impulse response is an exact rectangular pulse of length $N = 256$. If a flash of light occurs, after exactly 256 samples, the flash falls out of the shift register and its influence becomes **identically zero (0.0000)**. It computes the *exact arithmetic average of a finite time window*.
- **Their "Kalman" Filter (IIR Filter):** Has an **Infinite Impulse Response**. Its impulse response decays exponentially ($(\frac{7}{8})^n$). It *never* reaches zero! A bright headlight flash that occurred 20 minutes ago still has a lingering mathematical weight on the display. It does not measure a distinct time window.

### 10.3 The Fixed-Point Truncation Disaster
In our simulation benchmarks:
- Because the $K = 1/8$ filter was constrained to 6 bits (3 integer, 3 fraction) to save chips, the fractional accumulator suffered from severe truncation bias.
- When light changed from Level 6 to Level 2:
  * Our CIC moving average settled at Level 2 in **$236\text{ seconds}$** with a mean error of **$-0.01$ levels**.
  * The "Kalman" filter took **$574\text{ seconds}$** and became **stuck at Level 3 permanently**, unable to reach Level 2 due to round-off error!

---

# PART III: COMPLETE CIRCUIT WALKTHROUGH

Now, let us examine every single sheet and trace every signal through the hardware.

---

## 11. Stage 1: Photons to Clean DC (Sheet 2 of Schematic)

### 11.1 The LDR Voltage Divider
- Power rail: $+5\text{ V}$.
- Upper element: `GL5528` LDR ($R_{LDR} \in [200\ \Omega, 1\text{ M}\Omega]$).
- Lower element: $R_{201} = 1\text{ k}\Omega$ (1% metal film).
- Node voltage $V_{LDR}$ increases as illumination increases.

### 11.2 The Passive RC Pre-Filter
- Series resistor: $R_{202} = 10\text{ k}\Omega$.
- Shunt capacitor: $C_{201} = 1\ \mu\text{F}$ polyester film capacitor to $\text{GND}$.
- Cutoff frequency:
  $$f_1 = \frac{1}{2\pi \cdot 10\text{ k}\Omega \cdot 1\ \mu\text{F}} \approx 15.9\text{ Hz}$$
- Attenuates very high frequency electromagnetic noise and provides the first pole of our 3rd-order filter.

### 11.3 The Unity-Gain Buffer (`U1B` LM358)
- Input: Pin 5 ($IN2+$) connects to $V_{RC}$.
- Feedback: Pin 6 ($IN2-$) connects directly to Pin 7 ($OUT2$).
- Provides high input impedance ($> 1\text{ M}\Omega$) to prevent loading the $1\ \mu\text{F}$ capacitor, and low output impedance ($< 1\ \Omega$) to drive the Sallen-Key stage.

### 11.4 The 2nd-Order Sallen-Key Low-Pass Filter (`U1A` LM358)
- Equal-component Sallen-Key architecture:
  * $R_{203} = 10\text{ k}\Omega$, $R_{204} = 10\text{ k}\Omega$.
  * $C_{202} = 10\ \mu\text{F}$ non-polar capacitor (feedback loop from $OUT1$ to inter-resistor node).
  * $C_{203} = 10\ \mu\text{F}$ capacitor to $\text{GND}$.
- Pin 3 ($IN1+$) connects to $R_{204}$.
- Pin 2 ($IN1-$) connects directly to Pin 1 ($OUT1$).
- Cutoff frequency:
  $$f_c = \frac{1}{2\pi \cdot 10\text{ k}\Omega \cdot 10\ \mu\text{F}} \approx 1.59\text{ Hz}$$
- Damping factor $\zeta = 1.0$ ($Q = 0.5$, critically damped).
- Output: Pin 1 ($OUT1$) delivers $V_{FILT}$—a rock-solid, flicker-free analog DC potential representing true ambient sunlight.

---

## 12. Stage 2: Clean DC to 3-Bit Binary (Sheet 2 & Sheet 3)

### 12.1 The Logarithmic Voltage Divider Ladder
Eight 1% resistors in series connect from $+5\text{ V}$ to $\text{GND}$:
- $+5\text{ V}$
- $\downarrow R_{218} = 3.9\text{ k}\Omega \rightarrow V_{th7} = \mathbf{3.07\text{ V}}$
- $\downarrow R_{217} = 2.2\text{ k}\Omega \rightarrow V_{th6} = \mathbf{1.98\text{ V}}$
- $\downarrow R_{216} = 1.5\text{ k}\Omega \rightarrow V_{th5} = \mathbf{1.23\text{ V}}$
- $\downarrow R_{215} = 820\ \Omega \rightarrow V_{th4} = \mathbf{0.83\text{ V}}$
- $\downarrow R_{214} = 560\ \Omega \rightarrow V_{th3} = \mathbf{0.55\text{ V}}$
- $\downarrow R_{213} = 330\ \Omega \rightarrow V_{th2} = \mathbf{0.39\text{ V}}$
- $\downarrow R_{212} = 220\ \Omega \rightarrow V_{th1} = \mathbf{0.28\text{ V}}$
- $\downarrow R_{211} = 560\ \Omega \rightarrow \text{GND}$

Total ladder resistance: $10,090\ \Omega \approx 10.09\text{ k}\Omega$. Ladder current: $0.496\text{ mA}$.
All 7 thresholds connect to the inverting ($-$) pins of comparators 1 through 7 (`U2` and `U3` `LM339`).

### 12.2 Comparator Schmitt Hysteresis
$V_{FILT}$ drives seven parallel network branches:
- Each branch passes through an input resistor $R_{in} = 10\text{ k}\Omega$ into the non-inverting ($+$) pin of a comparator.
- A feedback resistor $R_f = 1\text{ M}\Omega$ connects from the comparator output pin back to its non-inverting ($+$) pin.
- A pull-up resistor $R_{pull} = 3.3\text{ k}\Omega$ connects from the output pin to $+5\text{ V}$.
- Hysteresis band (ideal 0 V / 5 V output):
  $$\Delta V_{hyst} = 5\text{ V} \cdot \frac{10\text{ k}\Omega}{1\text{ M}\Omega + 10\text{ k}\Omega} \approx 49.5\text{ mV}$$
- Real value: the LM339 output LOW is about $0.15\text{ V}$, not $0\text{ V}$, so the band shrinks to $\approx 48.4\text{ mV}$; LTspice measures $48.8$–$48.9\text{ mV}$ (full derivation in Viva Q6).

### 12.3 Thermometer-to-Binary Priority Encoder (Sheet 3)
The 7 comparator outputs ($C_1$ through $C_7$) form a thermometer code:
- Inverters `U4` (`74HC04`) produce inverted signals $\overline{C_2}, \overline{C_4}, \overline{C_6}$.
- AND gates `U5` (`74HC08`) generate intermediate minterms:
  * $T_1 = C_2 \cdot \overline{C_4}$
  * $T_2 = C_5 \cdot \overline{C_6}$
  * $T_3 = C_3 \cdot \overline{C_4}$
  * $T_4 = C_1 \cdot \overline{C_2}$
- OR gates `U6` (`74HC32`) combine minterms to produce the final 3-bit binary code:
  * $X_2 = C_4$
  * $X_1 = C_6 + T_1$
  * $X_0 = C_7 + T_2 + T_3 + T_4$
$X_2, X_1, X_0$ represents the instantaneous quantized light level from $0$ (`000`) to $7$ (`111`).

---

## 13. Stage 3: Feature 3 Stability Hold Circuit (Sheet 4)

```
CLK_S (555) ──────► U10/U11 Clock (Capture XS on Rising Edge)
                     │
                     ▼
             XS2..XS0 ──┬──► XP2..XP0 (Shift into U11/U12 on same edge)
                        │     │
                        ▼     ▼
                    [ XOR U13 ]
                        │
                        ▼
                    [ OR U14 ] ──► DIFF ──► Resets Counter U16-U18 if DIFF = 1
                                             Count to 4095 if DIFF = 0
                                             At 4095: DONE = 1
                                             
CLK_Sn (Inverted) ──► U19 AND Gate (Gated by EN = DONE + BYPASS)
                        │
                        ▼
                   CLK_DISP ──► Clocks Display Reg U20/U21 on Falling Edge!
```

### 13.1 Stability Clock Generation
`U7` (`NE555`) generates clock $CLK\_S$:
- Resistors: $R_{301} = 4.7\text{ k}\Omega$, $R_{302} = 2.7\text{ k}\Omega$, Potentiometer $RV_{301} = 50\text{ k}\Omega$ linear.
- Capacitor: $C_{301} = 1\ \mu\text{F}$ film capacitor.
- Toggle switch $SW_{301}$ allows opening the circuit to switch to $C_{302} = 10\text{ nF}$ (100x Fast Demo Mode).
- Period $T_{CLK\_S} \in [7.0\text{ ms}, 76.3\text{ ms}]$.

### 13.2 Sampling and Previous Registers
- `U10` and `U11` (Dual D flip-flops `74LS74`) clock in $X_2, X_1, X_0$ on the rising edge of $CLK\_S$, outputting $XS_2, XS_1, XS_0$ (Current Sample).
- `U11` and `U12` clock in $XS_2, XS_1, XS_0$ on the *same* rising edge, outputting $XP_2, XP_1, XP_0$ (Previous Sample).

### 13.3 Difference Detection (XOR & OR Tree)
- `U13` (`74LS86` Quad XOR):
  $$DF_2 = XS_2 \oplus XP_2, \quad DF_1 = XS_1 \oplus XP_1, \quad DF_0 = XS_0 \oplus XP_0$$
- `U14` (`CD4075` 3-input CMOS OR gate):
  $$DIFF = DF_2 + DF_1 + DF_0$$
- If any bit changed between the current sample and previous sample, $DIFF$ goes HIGH ($1$).
- $CLRQ = DIFF + RST\_S$ drives inverter `U15` (`74LS04`), asserting active-low $CNT\_CLRn = 0$, which immediately resets all three counter chips (`U16, U17, U18`) to zero.

### 13.4 The 12-Bit Counter Chain
- `U16, U17, U18` (`74LS161` 4-bit synchronous binary counters):
  * `U16` counts bits $0\dots 3$.
  * `U17` counts bits $4\dots 7$, enabled by `U16` $RCO$.
  * `U18` counts bits $8\dots 11$, enabled by `U17` $RCO$.
- When the count reaches $4,095$ ($1111\ 1111\ 1111_2$), `U18` Pin 15 ($RCO$) goes HIGH: $DONE = 1$.
- Inverter `U15` creates $DONE\_n = 0$, which feeds back to $ENP$ on all three counters, freezing the counters at 4095 so they do not roll over.

### 13.5 Load Gating and Race-Free Latching
- `U14` (OR gate gate L) computes $EN = DONE + BYPASS$.
- `U19` (`74LS08` AND gate) computes:
  $$CLK\_DISP = \overline{CLK\_S} \cdot EN$$
- Notice that $\overline{CLK\_S}$ is the **inverted** clock!
- While $EN = 1$, $CLK\_DISP$ generates a rising edge at the **falling edge** of the main clock, exactly half a period after the sampling registers updated. This guarantees maximum setup and hold time margin!
- Display registers `U20/U21` (`74LS74`) latch $XS$ into $D1A, D1B, D1C$, which drive Display 1.

### 13.6 Decimal Point Waiting LED
- Gate 4 of `U4` (`74HC04`) inverts $EN$:
  $$WAIT = \overline{EN}$$
- While the counter is counting from 0 to 4094, $EN = 0 \rightarrow WAIT = 1$.
- $WAIT$ connects via resistor $R_{620} = 470\ \Omega$ to Pin 5 ($DP$) of Common-Cathode display $DS1$. The DP LED is lit while waiting, and extinguishes the instant count 4095 is reached!

### 13.7 Bypass Switch
- Slide switch $SW_{331}$ controls transistor $Q_1$ (`BC547`):
  * In **Hold ON** mode ($GND$), $Q_1$ is OFF, $BYP\_n = 1$, $BYPASS = 0$. The 30–300s timer operates normally.
  * In **Bypass** mode ($+5\text{ V}$), $Q_1$ saturates, pulling $BYP\_n = 0$. Inverter `U4` forces $BYPASS = 1 \rightarrow EN = 1$. Display 1 follows every sample immediately without delay!

---

## 14. Stage 4: Feature 4 256-Sample Moving Average (Sheet 5)

```
555 Clock ──► Prescaler U22 (÷16) ──► CLK_A 
                                        │
                                        ▼
ADC (X2..X0) ──► Adder U28/U29 ──► Latch U30 (F6..F0) ──┐
                         ▲                │             │ (Loop 16 times)
                         └────────────────┘             ▼
                                             P6..P4 (Sub-average Xnew)
                                                        │
                      ┌─────────────────────────────────┴──────────────────┐
                      ▼                                                    ▼
             Delay Line U31-U36                                    Subtractor U37
           (16-block 74HC595 FIFO)                              computes Xnew - Xold
                      │                                                    │
                      ▼                                                    ▼
             Xold (Oldest Block) ──────────────────────────────► Running Accumulator U38/U39
                                                                 latched in U40-U43
                                                                           │
                                                                           ▼
                                                                 Display 2 (S6..S4)
```

### 14.1 Clocks and Decimation
- `U8` (`NE555`) with pot $RV_{311} = 200\text{ k}\Omega$ generates $CLK\_555A$ ($T \in [72\text{ ms}, 349\text{ ms}]$).
- `U22` (`74LS161`) divides this clock by 16 at Pin 11 ($QD$), producing a $50\%$ duty cycle clock $CLK\_A$.
- `U23` (`74LS161`) counts 16 rising edges of $CLK\_A$. On count 15, $RCO$ asserts $BLK\_END = 1$.
- `U25` (AND gate 1) computes:
  $$DCLK = BLK\_END \cdot \overline{CLK\_A}$$
  This generates exactly **one clean pulse** at the falling edge of tick 15, signifying the completion of a 16-sample block!

### 14.2 Sub-Stage 4A: 16-Sample Block Accumulator
- Adders `U28` and `U29` (`74LS83`) add incoming 3-bit sample $X_2, X_1, X_0$ to the running 7-bit accumulation $F_6..F_0$ stored in octal D-latch `U30` (`74LS273`).
- **Half-LSB Preload Rounding:**
  When $BLK\_END = 1$, AND gates `U25/U26` force inputs $G_0, G_1, G_2, G_4, G_5, G_6 = 0$, while OR gate `U27` forces bit $G_3 = 1$ ($+8$).
  On the very next clock tick, `U30` is cleared and loaded with $+8$ instead of $0$!
  The sum across 16 samples is therefore $\Sigma + 8$.
  Dropping the lower 4 bits (dividing by 16) yields:
  $$P_6, P_5, P_4 = \lfloor \frac{\Sigma + 8}{16} \rfloor = \mathbf{\text{round}\left(\frac{\Sigma}{16}\right)}$$
  $P_6, P_5, P_4$ represents the unbiased rounded 3-bit sub-window average $X_{new}$!

### 14.3 Sub-Stage 4B: 16-Block Delay Line (6x `74HC595`)
- Three bits ($P_6, P_5, P_4$) must be delayed by 16 blocks.
- We use six 8-bit shift registers:
  * Bit 2 ($P_6$): `U31` (stages 1–8) chained into `U32` (stages 9–16). Output is $XO_2$.
  * Bit 1 ($P_5$): `U33` (stages 1–8) chained into `U34` (stages 9–16). Output is $XO_1$.
  * Bit 0 ($P_4$): `U35` (stages 1–8) chained into `U36` (stages 9–16). Output is $XO_0$.
- All six shift registers are clocked simultaneously by $DCLK$.
- The values emerging from stage 16 ($XO_2, XO_1, XO_0$) represent $X_{old}$—the block average that occurred exactly 16 blocks (one full window) ago!

### 14.4 Sub-Stage 4C: Two's Complement Subtractor
`U37` (`74LS83` 4-bit adder) computes $X_{new} - X_{old}$:
- Input $A$: $P_4, P_5, P_6$ ($X_{new}$).
- Input $B$: Inverted bits of $X_{old}$ ($\overline{XO_0}, \overline{XO_1}, \overline{XO_2}$) from NOT gates `U24`.
- Carry-in: $C_0$ tied permanently to $+5\text{ V}$ ($+1$).
- Bit 4 input $B_4$ tied to $+5\text{ V}$ ($1$) and $A_4$ tied to $\text{GND}$ ($0$) for arithmetic sign extension.
- Output: 4-bit signed two's complement difference $DD_3, DD_2, DD_1, DD_0$ ($X_{new} - X_{old}$).

### 14.5 Sub-Stage 4D: Running Accumulator & Output Display
- Adders `U38` and `U39` (two `74LS83` adders cascaded to 8 bits) add difference $DD$ to current running sum $S_6..S_0$:
  $$N = S + DD$$
  Sign bit $DD_3$ is connected to upper adder inputs $B_1, B_2, B_3, B_4$ of `U39` to sign-extend negative differences properly.
- The new sum $N$ is clocked into seven flip-flops `U40, U41, U42, U43` (`74LS74`) by $DCLK$.
- **Unbiased Output Rounding:**
  On system reset (or pressing the AVG RESET button $SW_{321}$), flip-flop `U41` (bit $S_3$, weight 8) is wired to active-low $PRE$ (preset to 1), while all other flip-flops are wired to $CLR$.
  The running sum initializes to $+8$.
  The top 3 bits driving Display 2 are $S_6, S_5, S_4$:
  $$\text{Display 2} = \lfloor \frac{S + 8}{16} \rfloor = \mathbf{\text{round}\left(\frac{\Sigma_{256}}{256}\right)}$$
  Display 2 continuously shows the mathematically exact, rounded 256-sample moving average, updating smoothly every 18 to 56 seconds!

---

## 15. Stage 5: Output Decoders & Displays (Sheet 6)

### 15.1 Decoders
Two identical gate-level decoders translate 3-bit binary to common-cathode 7-segment patterns:
- Display 1 Decoder: `U44`–`U50` (7 gate ICs: NOT, AND, OR, XOR) driven by $D1A, D1B, D1C$.
- Display 2 Decoder: `U51`–`U57` (7 gate ICs: NOT, AND, OR, XOR) driven by $S_6, S_5, S_4$.

### 15.2 Current-Limiting Resistors & Displays
- Displays: Two `5161AS` common-cathode 7-segment LED displays.
- Pins 3 and 8 (common cathodes) are tied to $\text{GND}$.
- Every segment anode ($a$ through $g$) connects through a **$330\ \Omega$ current-limiting resistor** to its decoder output:
  $$I_{seg} = \frac{V_{OH} - V_{LED}}{R} = \frac{4.2\text{ V} - 1.8\text{ V}}{330\ \Omega} \approx 7.2\text{ mA per segment}$$
- Display 1 Pin 5 ($DP$) connects through a $470\ \Omega$ resistor to $WAIT$.

---

# PART IV: REAL-WORLD ENGINEERING PITFALLS & SOLUTIONS

Building a circuit on paper is easy; making 57 physical chips work reliably on a breadboard requires solving practical physics problems. Here are the 7 major bugs discovered and solved during development:

---

### Bug 1: The LDR Saturation Bug ($R_{201} = 10\text{ k}\Omega \rightarrow 1\text{ k}\Omega$)
- **Problem:** Early schematics used $R_{201} = 10\text{ k}\Omega$. Under typical indoor desk lighting ($100\text{ lux}$), the LDR resistance is $\approx 1.5\text{ k}\Omega$. The divider output reached $4.3\text{ V}$, saturating the ADC at Level 7. The circuit could only measure deep dusk.
- **Solution:** Changed $R_{201}$ to $1\text{ k}\Omega$. At $100\text{ lux}$, $V_{LDR} \approx 2.0\text{ V}$ (Level 6). At $10\text{ lux}$, $V_{LDR} \approx 0.31\text{ V}$ (Level 1). The dynamic range expanded to cover $8\text{ lux}$ to $930\text{ lux}$.

### Bug 2: The LM358 Single-Supply Ceiling ($3.5\text{ V}$ Rail Limit)
- **Problem:** An `LM358` op-amp powered by $+5\text{ V}$ cannot output more than $V_{CC} - 1.5\text{ V} = 3.5\text{ V}$. A standard linear ADC ladder has thresholds up to $4.375\text{ V}$. Levels 6 and 7 could never turn on.
- **Solution:** Re-engineered the reference resistor ladder to stop at $3.07\text{ V}$ (Threshold 7), ensuring all 8 levels are cleanly reachable.

### Bug 3: The Stability Hold Duration Bug (1x `74LS161` $\rightarrow$ 3x `74LS161`)
- **Problem:** The original design attempted to achieve a 300-second hold time using a single 4-bit counter (16 counts) and a large electrolytic capacitor on the 555 timer. To get $300\text{ s}$ across 16 counts, each 555 tick had to be $18.75\text{ seconds}$ ($R = 100\text{ k}\Omega, C = 270\ \mu\text{F}$). Large electrolytic capacitors leak more current than they charge, making the timer stall and fail completely!
- **Solution:** Replaced the leaky electrolytic capacitor with a precision $1\ \mu\text{F}$ film capacitor. Ran the 555 timer at a fast rate ($7.0\text{ ms}$ to $76.3\text{ ms}$) and cascaded **three** `74LS161` counters to count $4,096$ ticks:
  $$T_{hold} = 4,096 \times 76.3\text{ ms} = \mathbf{312\text{ seconds}}$$
  Timing is rock-solid and drift-free!

### Bug 4: The DP Waiting Indicator Blink Bug
- **Problem:** In early testing, the Decimal Point LED was wired directly to the XOR change detector output ($DIFF$). However, when a light level changes, $DIFF$ goes HIGH for *only one clock tick* (because on the next tick, $XP$ catches up with $XS$ and $DIFF$ returns to 0). The DP LED merely emitted an invisible 10-millisecond flash!
- **Solution:** Inverted the counter completion signal: $WAIT = \overline{EN}$. The DP LED now stays solidly illuminated for the entire 30 to 300 seconds that the counter is validating the change, and turns off the exact moment Display 1 updates.

### Bug 5: Comparator Chattering at Threshold Boundaries
- **Problem:** When ambient light sat near a threshold (e.g., $1.23\text{ V}$), microvolt electrical noise caused the comparator to output over $1,400$ bounces in 20 seconds, continuously clearing the stability counter.
- **Solution:** Added $10\text{ k}\Omega$ input resistors and $1\text{ M}\Omega$ positive feedback resistors to all 7 comparators, establishing a Schmitt-trigger hysteresis deadband of about $49\text{ mV}$ ($49.5\text{ mV}$ ideal, $48.9\text{ mV}$ in LTspice).

### Bug 6: The Truncation Rounding Bias ($-0.5$ Level Error)
- **Problem:** In digital arithmetic, dividing an integer sum by 16 via right bit-shifting discards the remainder ($\lfloor \Sigma/16 \rfloor$). In a moving average, rounding down on every step introduces a cumulative negative bias of approximately $-0.37$ to $-0.5$ levels. Display 2 consistently read lower than true light intensity.
- **Solution:** Implemented $+8$ half-LSB hardware preloading in Stage 4A (OR gate `U27`) and $+8$ preset initialization in Stage 4B (flip-flop `U41` tied to $PRE$). Adding $\frac{N}{2}$ before dividing implements unbiased rounding:
  $$\lfloor \frac{\Sigma + 8}{16} \rfloor = \text{round}\left(\frac{\Sigma}{16}\right)$$
  Mean tracking error dropped from $-0.37$ to **$-0.01$ levels** (zero bias)!

### Bug 7: The TTL-to-CMOS Voltage Mismatch
- **Problem:** `74LS` TTL outputs guarantee a HIGH level of only $V_{OH} \approx 2.7\text{ V} - 3.4\text{ V}$. However, `74HC` and `CD4075` CMOS inputs powered by $+5\text{ V}$ require $V_{IH} \ge 3.5\text{ V}$. Direct connections caused intermittent floating logic levels.
- **Solution:** Added $4.7\text{ k}\Omega$ pull-up resistors to $+5\text{ V}$ on all 14 boundary nets where a `74LS` chip drives a CMOS chip.

---

# PART V: COMPLETE END-TO-END STEP-BY-STEP TRACE WITH CONCRETE NUMERICAL EXAMPLES

To truly understand how this hardware behaves in the real world, let us walk through three complete, concrete physical scenarios, tracing the exact voltages, logic bits, counter values, adder sums, and 7-segment LED segments step-by-step from start to finish.

---

## Scenario 1: Transition from Dim Room (Level 2) to Overcast Daylight (Level 6)

### Initial Steady-State Condition:
- Room is dim: Illumination $\approx 25\text{ lux}$.
- LDR resistance: $R_{LDR} \approx 11.5\text{ k}\Omega$.
- Divider voltage:
  $$V_{LDR} = 5\text{ V} \cdot \frac{1\text{ k}\Omega}{11.5\text{ k}\Omega + 1\text{ k}\Omega} \approx 0.40\text{ V}$$
- This sits between $V_{th2} = 0.39\text{ V}$ and $V_{th3} = 0.55\text{ V}$.
- Flash ADC outputs: $C_1 = 1, C_2 = 1, C_3..C_7 = 0$.
- Priority Encoder outputs: **$X_2 X_1 X_0 = 010_2$ (Decimal 2)**.
- Both Display 1 and Display 2 have settled and show the digit **"2"**.
- Feature 3 stability counter is at count 4,095 ($DONE = 1$), so the Decimal Point ($DP$) LED is **OFF**.

---

### Step 1: The Window Blinds Open (Photons Strike the Sensor)
At time $t = 0.0\text{ s}$, the window blinds are opened. Bright overcast daylight floods the room:
- New illumination: $\approx 250\text{ lux}$.
- The photons hit the cadmium sulfide semiconductor lattice of the `GL5528` LDR, liberating charge carriers (electron-hole pairs).
- LDR resistance plummets from $11.5\text{ k}\Omega$ down to **$R_{LDR} = 1.50\text{ k}\Omega$**.

---

### Step 2: Analog Divider & 3rd-Order Filtering
- The voltage divider with $R_{201} = 1\text{ k}\Omega$ produces:
  $$V_{LDR} = 5\text{ V} \cdot \frac{1.0\text{ k}\Omega}{1.5\text{ k}\Omega + 1.0\text{ k}\Omega} = 5\text{ V} \cdot \frac{1.0}{2.5} = \mathbf{2.00\text{ V}}$$
- However, $100\text{ Hz}$ room lamp ripple ($\approx 50\text{ mV}$ peak-to-peak) is riding on this signal.
- The signal enters the passive pre-filter ($R_{202} = 10\text{ k}\Omega, C_{201} = 1\ \mu\text{F}$) and the unity-gain buffer `U1B` (`LM358`).
- It passes into the 2nd-order Sallen-Key low-pass filter (`U1A`).
- The $100\text{ Hz}$ ripple is attenuated by $-88\text{ dB}$ (reduced by a factor of 25,000 to less than 2 microvolts).
- Output $V_{FILT}$ rises smoothly and monotonically without overshoot, settling at exactly **$V_{FILT} = 2.00\text{ V}$** within $0.21\text{ seconds}$.

---

### Step 3: Flash ADC Quantization & Threshold Comparison
$V_{FILT} = 2.00\text{ V}$ is fed simultaneously through $10\text{ k}\Omega$ resistors to the non-inverting ($+$) pins of all 7 comparators (`U2` and `U3` `LM339`).
The inverting ($-$) pins are connected to the reference ladder thresholds:
- Comparator 1: Is $2.00\text{ V} > 0.28\text{ V}$ ($V_{th1}$)? $\rightarrow$ **YES $\rightarrow C_1 = 1$**
- Comparator 2: Is $2.00\text{ V} > 0.39\text{ V}$ ($V_{th2}$)? $\rightarrow$ **YES $\rightarrow C_2 = 1$**
- Comparator 3: Is $2.00\text{ V} > 0.55\text{ V}$ ($V_{th3}$)? $\rightarrow$ **YES $\rightarrow C_3 = 1$**
- Comparator 4: Is $2.00\text{ V} > 0.83\text{ V}$ ($V_{th4}$)? $\rightarrow$ **YES $\rightarrow C_4 = 1$**
- Comparator 5: Is $2.00\text{ V} > 1.23\text{ V}$ ($V_{th5}$)? $\rightarrow$ **YES $\rightarrow C_5 = 1$**
- Comparator 6: Is $2.00\text{ V} > 1.98\text{ V}$ ($V_{th6}$)? $\rightarrow$ **YES $\rightarrow C_6 = 1$**
- Comparator 7: Is $2.00\text{ V} > 3.07\text{ V}$ ($V_{th7}$)? $\rightarrow$ **NO $\rightarrow C_7 = 0$**

The comparators output a 7-bit Thermometer Code:
$$C_7 C_6 C_5 C_4 C_3 C_2 C_1 = \mathbf{0111111_2}$$

---

### Step 4: Gate-Level Priority Encoding to Binary `110`
The thermometer code bits enter gate chips `U4` (`74HC04`), `U5` (`74HC08`), and `U6` (`74HC32`):
1. **Bit $X_2$ (MSB):**
   $$X_2 = C_4 = \mathbf{1}$$
   *(Takes zero gates; wire straight from comparator 4!)*
2. **Bit $X_1$:**
   $$\overline{C_4} = \overline{1} = 0 \rightarrow T_1 = C_2 \cdot \overline{C_4} = 1 \cdot 0 = 0$$
   $$X_1 = C_6 + T_1 = 1 + 0 = \mathbf{1}$$
3. **Bit $X_0$ (LSB):**
   $$\overline{C_6} = \overline{1} = 0 \rightarrow T_2 = C_5 \cdot \overline{C_6} = 1 \cdot 0 = 0$$
   $$T_3 = C_3 \cdot \overline{C_4} = 1 \cdot 0 = 0$$
   $$\overline{C_2} = \overline{1} = 0 \rightarrow T_4 = C_1 \cdot \overline{C_2} = 1 \cdot 0 = 0$$
   $$X_0 = C_7 + T_2 + T_3 + T_4 = 0 + 0 + 0 + 0 = \mathbf{0}$$

**Output from Encoder:**
$$X_2 X_1 X_0 = \mathbf{110_2 \quad (\text{Decimal } 6)}$$

---

### Step 5: Feature 3 Stability Hold Validation (The 30-Second Countdown)
The 3-bit code `110` reaches Feature 3 on Sheet 4:
1. **First Clock Tick of $CLK\_S$:**
   - Flip-flops `U10/U11` clock in the new value: $XS = 110_2$ (Current).
   - Flip-flops `U11/U12` still hold the old value: $XP = 010_2$ (Previous).
2. **XOR Difference Detection (`U13` 74LS86):**
   - $DF_2 = XS_2 \oplus XP_2 = 1 \oplus 0 = \mathbf{1}$ (Mismatch detected on Bit 2!)
   - $DF_1 = XS_1 \oplus XP_1 = 1 \oplus 1 = \mathbf{0}$
   - $DF_0 = XS_0 \oplus XP_0 = 0 \oplus 0 = \mathbf{0}$
3. **Counter Reset:**
   - OR gate `U14` combines differences: $DIFF = DF_2 + DF_1 + DF_0 = 1 + 0 + 0 = \mathbf{1}$.
   - $DIFF = 1$ forces $CLRQ = 1 \rightarrow CNT\_CLRn = 0$.
   - **Counters `U16, U17, U18` are asynchronously reset to 0!**
   - $DONE$ immediately drops to $0$.
4. **Visual "Waiting" Indication:**
   - $EN = DONE + BYPASS = 0 + 0 = 0$.
   - Gate 4 of `U4` inverts $EN$: $WAIT = \overline{EN} = \overline{0} = \mathbf{1}$ (Logic HIGH, $+5\text{ V}$).
   - Current flows from $WAIT$ through $R_{620} = 470\ \Omega$ into Pin 5 of Display 1.
   - **The Decimal Point (`DP`) LED on Display 1 lights up!**
   - Crucially, the display register clock gate `U19` ($CLK\_DISP = \overline{CLK\_S} \cdot EN$) is blocked because $EN = 0$.
   - **Display 1 continues showing the old digit "2"!**
5. **The 30-Second Timing Run:**
   - On the very next clock tick, $XP$ catches up with $XS$ ($XP = 110_2$).
   - Now $XS = XP \rightarrow DIFF = 0 \rightarrow CNT\_CLRn = 1$ (Counters are released to count).
   - The 555 clock $CLK\_S$ ticks every $7.32\text{ ms}$ ($RV_{301}$ set to $30\text{ s}$ minimum).
   - The 12-bit counter counts sequentially:
     $$\text{Tick 1: } 000000000001_2 \dots \text{Tick 1000: } 001111101000_2 \dots \text{Tick 4095: } 111111111111_2$$
   - Throughout these 30 seconds:
     * Display 1 remains at **"2"**.
     * The DP LED remains **solidly ON**.
6. **Completion and Latch (Tick 4,095):**
   - After exactly $4,095$ ticks ($\approx 30.0\text{ seconds}$), `U18` Pin 15 ($RCO$) goes HIGH: $DONE = \mathbf{1}$.
   - $DONE = 1$ asserts $EN = 1 \rightarrow WAIT = \overline{EN} = \mathbf{0}$.
   - **The Decimal Point (`DP`) LED turns OFF!**
   - At the falling edge of $CLK\_S$, AND gate `U19` fires a rising edge on $CLK\_DISP$.
   - Display register `U20/U21` latches $XS = 110_2$ into outputs $D1A = 1, D1B = 1, D1C = 0$.

---

### Step 6: Display 1 Gate-Level Decoder (Illuminating the Digit "6")
The binary signals $A = D1A = 1$, $B = D1B = 1$, $C = D1C = 0$ enter the gate-level decoder (`U44` through `U50`):
1. **Inverters (`U44`):**
   - $\overline{A} = 0$, $\overline{B} = 0$, $\overline{C} = 1$.
2. **Intermediate Product Term $P$ (`U46`, `U47`):**
   - $A \oplus C = 1 \oplus 0 = 1$.
   - $P = \overline{B} \cdot (A \oplus C) = 0 \cdot 1 = \mathbf{0}$.
3. **Evaluating Segments $a$ through $g$:**
   - **Segment $a$:**
     $$a = \overline{P} = \overline{0} = \mathbf{1} \rightarrow \text{Segment } a \text{ turns ON}$$
   - **Segment $b$:**
     $$B \oplus C = 1 \oplus 0 = 1 \rightarrow \overline{B \oplus C} = 0$$
     $$b = \overline{A} + \overline{B \oplus C} = 0 + 0 = \mathbf{0} \rightarrow \text{Segment } b \text{ remains OFF!}$$
   - **Segment $c$:**
     $$c = A + B + \overline{C} = 1 + 1 + 1 = \mathbf{1} \rightarrow \text{Segment } c \text{ turns ON}$$
   - **Segment $d$:**
     $$A \cdot B \cdot C = 1 \cdot 1 \cdot 0 = 0 \rightarrow P + ABC = 0 + 0 = 0$$
     $$d = \overline{P + ABC} = \overline{0} = \mathbf{1} \rightarrow \text{Segment } d \text{ turns ON}$$
   - **Segment $e$:**
     $$e = \overline{C} \cdot (\overline{A} + B) = 1 \cdot (0 + 1) = \mathbf{1} \rightarrow \text{Segment } e \text{ turns ON}$$
   - **Segment $f$:**
     $$f = (\overline{B} \cdot \overline{C}) + (A \cdot \overline{B \oplus C}) \dots \text{from truth table for } 110_2: \mathbf{1} \rightarrow \text{Segment } f \text{ turns ON}$$
   - **Segment $g$ (Middle Bar):**
     $$A \oplus B = 1 \oplus 1 = 0$$
     $$B \cdot \overline{C} = 1 \cdot 1 = 1$$
     $$g = (A \oplus B) + (B \cdot \overline{C}) = 0 + 1 = \mathbf{1} \rightarrow \text{Segment } g \text{ turns ON}$$

#### Physical LED Pattern on Display 1:
```
       ── a ──       (ON)
      │       │
      f       b      (f: ON,  b: OFF)
      │       │
       ── g ──       (ON)
      │       │
      e       c      (e: ON,  c: ON)
      │       │
       ── d ──  ● DP (d: ON,  DP: OFF)
```
**Display 1 presents a crisp, unmistakable digit "6"!**

---

### Step 7: Feature 4 Continuous Moving Average Trace (Updating Display 2)
While Display 1 was validating stability, the exact same binary value `110` ($6$) was entering Stage 4:

#### 1. Stage 4A (16-Sample Block Accumulation):
- $CLK\_A$ samples light once every $T_{avg}/256 \approx 1.17\text{ seconds}$.
- At the start of the block, `U27` preloads $+8$ into the accumulator.
- Sixteen consecutive samples of Level 6 are added:
  $$\Sigma = (\text{Preload } 8) + (16 \times 6) = 8 + 96 = \mathbf{104}$$
  In 8-bit binary: $104 = \mathbf{0110\ 1000_2}$.
- At tick 15, $BLK\_END$ pulses. The top 3 bits (dropping the lower 4 bits via division by 16) are:
  $$P_6 P_5 P_4 = 104 \gg 4 = \mathbf{0110_2} \rightarrow \mathbf{110_2 \quad (\text{Level } 6)}$$
  The sub-window average is exactly 6!

#### 2. Stage 4B (16-Block Sliding Window Queue):
- Value $X_{new} = 6$ is pushed into the 16-stage shift register delay line (`U31`–`U36`) by clock pulse $DCLK$.
- Emerging from the end of the 16-stage queue is the oldest block average from 15 minutes ago: $X_{old} = 2$.
- Subtractor `U37` (`74LS83`) computes:
  $$\Delta = X_{new} - X_{old} = 6 - 2 = \mathbf{+4}$$
- The 8-bit running accumulator (`U38/U39`) adds $+4$ to the previous running sum.
- Over the next 16 blocks (as the old Level 2 blocks leave the delay line and new Level 6 blocks fill it):
  * Block 1: Running sum $= 44 \rightarrow \lfloor 44/16 \rfloor = \mathbf{2}$
  * Block 4: Running sum $= 56 \rightarrow \lfloor 56/16 \rfloor = \mathbf{3}$
  * Block 8: Running sum $= 72 \rightarrow \lfloor 72/16 \rfloor = \mathbf{4}$
  * Block 12: Running sum $= 88 \rightarrow \lfloor 88/16 \rfloor = \mathbf{5}$
  * Block 16: All 16 blocks are now 6! Running sum $= (16 \times 6) + 8 = \mathbf{104}$.
  * Dividing by 16: $104 \gg 4 = \mathbf{6}$!
- **Display 2 smoothly and continuously climbs from 2 to 3, 4, 5, and locks cleanly onto 6!**

---

## Scenario 2: Transient Rejection (A 4-Second Car Headlight Flash)

This scenario demonstrates why Feature 3 exists and how it protects Display 1 from false alarms.

### Initial Condition:
- Nighttime: Ambient light is Level 1 ($XS = 001_2$).
- Display 1 shows **"1"**. DP is **OFF**. Stability counter is at 4,095 ($DONE = 1$).

### Event: Car Headlight Flash ($t = 0.0\text{ s}$ to $t = 4.0\text{ s}$):
1. **$t = 0.0\text{ s}$ (Flash hits sensor):**
   - High-beam car headlights illuminate the LDR for 4 seconds.
   - $V_{LDR}$ spikes to $3.2\text{ V}$.
   - All 7 comparators turn ON ($C_1..C_7 = 1$).
   - Priority Encoder outputs $X_2 X_1 X_0 = \mathbf{111_2 \quad (\text{Level } 7)}$.
2. **$t = 0.007\text{ s}$ (First clock tick of $CLK\_S$):**
   - $XS$ loads `111`. $XP$ holds `001`.
   - XOR gates: $DF_2 = 1 \oplus 0 = 1$, $DF_1 = 1 \oplus 0 = 1$, $DF_0 = 1 \oplus 1 = 0$.
   - $DIFF = 1 + 1 + 0 = \mathbf{1}$.
   - $DIFF = 1$ immediately asserts $CNT\_CLRn = 0$.
   - **Counters `U16, U17, U18` are instantly cleared to 0!**
   - $DONE$ drops to $0 \rightarrow EN = 0 \rightarrow WAIT = \overline{EN} = \mathbf{1}$.
   - **Display 1 Decimal Point (`DP`) lights up!**
   - Because $EN = 0$, clock gate `U19` blocks $CLK\_DISP$.
   - **Display 1 continues showing "1"!**
3. **$t = 0.0\text{ s}$ to $t = 3.99\text{ s}$ (Timer counts):**
   - With $T_{hold} = 30\text{ s}$, the counter needs to reach 4,096 ticks.
   - In 4 seconds, approximately $546$ clock ticks occur.
   - Counter advances: $0 \rightarrow 1 \dots \rightarrow 546$.
   - Because $546 \ll 4096$, $DONE$ remains $0$.
   - Display 1 still shows **"1"**.
4. **$t = 4.0\text{ s}$ (Car drives away):**
   - Headlight beam leaves the sensor.
   - Light drops back to Level 1 ($0.28\text{ V}$).
   - Flash ADC outputs return to $X = \mathbf{001_2}$.
5. **$t = 4.007\text{ s}$ (The Rejection Event):**
   - Sampling register $XS$ captures $001_2$.
   - Previous register $XP$ was holding $111_2$.
   - XOR gates detect difference: $DIFF = 1$.
   - $DIFF = 1$ **instantly clears the 12-bit counter back to 0!**
   - The 546 ticks accumulated during the flash are wiped out.
   - The counter restarts counting from 0 for Level 1.
   - After another 30 seconds of steady Level 1, $DONE$ returns to 1 and the DP turns off.

#### Engineering Outcome:
- Display 1 **never showed Level 7 for even a microsecond**!
- The 4-second transient spike was $100\%$ rejected by the digital hardware.

---

## Scenario 3: Gradual Sunset Transition (Tracing Moving Average Rounding)

This scenario demonstrates the mathematical precision of our $+8$ half-LSB rounding during a slow, 15-minute sunset.

### Environmental Conditions:
- The sun is setting over 15 minutes.
- Light drops gradually across the 16 blocks of Stage 4B:
  * Blocks 1 to 4: Level 4 (Sub-window average = 4)
  * Blocks 5 to 8: Level 3 (Sub-window average = 3)
  * Blocks 9 to 12: Level 2 (Sub-window average = 2)
  * Blocks 13 to 16: Level 1 (Sub-window average = 1)

### Mathematical Calculation Inside Stage 4B:
The true arithmetic sum of all 16 blocks is:
$$\Sigma_{true} = (4 \times 4) + (4 \times 3) + (4 \times 2) + (4 \times 1) = 16 + 12 + 8 + 4 = \mathbf{40}$$
The exact mathematical average is:
$$\text{Average}_{exact} = \frac{40}{16} = \mathbf{2.50}$$

### What Happens Without Half-LSB Rounding (Truncation Bias):
In naive digital division, dropping the lower 4 bits computes mathematical floor division:
$$\text{Display} = \lfloor \frac{40}{16} \rfloor = \mathbf{2}$$
Even though the true average is $2.50$ (which should round up to 3), truncation drops it to 2.

### What Happens With Our Hardware Rounding (+8 Preset):
In our Stage 4B circuit, flip-flop `U41` initializes bit 3 to $+8$.
The accumulator calculates:
$$\text{Internal Sum} = \Sigma_{true} + 8 = 40 + 8 = \mathbf{48}$$
In binary: $48 = \mathbf{0011\ 0000_2}$.
The top 3 bits driving Display 2 ($S_6, S_5, S_4$) are obtained by right-shifting by 4 bits:
$$\text{Display 2} = 48 \gg 4 = \mathbf{0011_2} = \mathbf{3}$$

#### Result:
The hardware correctly and cleanly rounds $2.50 \rightarrow \mathbf{3}$!
Whenever the remainder is $\ge 0.5$ ($\ge 8/16$), the display rounds up to the nearest integer. Whenever the remainder is $< 0.5$ ($< 8/16$), the display rounds down.
**Unbiased mathematical rounding is achieved purely through silicon wiring!**

---

# PART VI: VIVA VOCE DEFENSE ENCYCLOPEDIA

Here are the 20 most rigorous questions Dr. Logee could ask, paired with model answers:

---

### Q1: Walk me through the entire signal path from photon to Display 2.
> **Answer:** "Photons strike the `GL5528` LDR, modulating its resistance in a voltage divider with $R_{201} = 1\text{ k}\Omega$. The resulting voltage enters a 3rd-order anti-aliasing filter: a passive RC stage ($15.9\text{ Hz}$), an `LM358` isolation buffer, and a 2nd-order Sallen-Key low-pass filter ($1.59\text{ Hz}, Q=0.5$), which attenuates $50\text{ Hz}$ mains flicker by $-70.2\text{ dB}$. The clean DC potential enters a Flash ADC with 7 `LM339` comparators, an 8-resistor logarithmic ladder, and $50\text{ mV}$ Schmitt hysteresis. A gate priority encoder produces 3-bit binary $X_2, X_1, X_0$. For Display 2, Stage 4A accumulates 16 fast samples with a $+8$ preload offset. The resulting sub-average enters Stage 4B—a 16-stage delay line (`6x 74HC595`), a two's-complement subtractor (`74LS83`), and an 8-bit accumulator preset to $+8$. The top 3 bits ($S_6, S_5, S_4$) represent the exact 256-sample rounded moving average, which is decoded by gate logic into segments $a..g$ on Display 2."

### Q2: Why did you not use a Twin-T notch filter for 50 Hz rejection?
> **Answer:** "A Twin-T notch filter has an extremely narrow notch ($Q > 5$). Because standard commercial resistors and capacitors have $5\%$ to $10\%$ component tolerances, the notch frequency easily drifts to $47\text{ Hz}$ or $53\text{ Hz}$, leaving the $50\text{ Hz}$ flicker completely unattenuated. In contrast, our 3rd-order Sallen-Key low-pass filter has a broad $-60\text{ dB/decade}$ transition band starting at $1.59\text{ Hz}$. It guarantees at least $-70.2\text{ dB}$ attenuation across the entire $48\text{ Hz}$ to $52\text{ Hz}$ mains tolerance band, making it immune to component drift."

### Q3: What is the transfer function H(s) of your analog stage, and how did you derive it?
> **Answer:** "Because the `LM358` buffer provides near-infinite input impedance and zero output impedance, the passive RC pre-filter and Sallen-Key filter do not load each other. Their Laplace transfer functions multiply directly:
> $$H(s) = H_{RC}(s) \cdot H_{SK}(s) = \left(\frac{1}{1 + s/\omega_1}\right) \cdot \left(\frac{\omega_c^2}{s^2 + \frac{\omega_c}{Q}s + \omega_c^2}\right)$$
> With $R_1=10\text{ k}\Omega, C_1=1\ \mu\text{F} \rightarrow \omega_1 \approx 100\text{ rad/s}$ ($15.9\text{ Hz}$), and $R=10\text{ k}\Omega, C=10\ \mu\text{F} \rightarrow \omega_c \approx 10\text{ rad/s}$ ($1.59\text{ Hz}$) with $Q = 0.5$."

### Q4: Why is Q = 0.5 chosen for the Sallen-Key stage instead of Butterworth Q = 0.707?
> **Answer:** "A Butterworth filter ($Q = 0.707$) has a maximally flat magnitude response, but exhibits transient overshoot ($\approx 4.3\%$) in the time domain when subjected to a sudden step change in light. $Q = 0.5$ corresponds to two identical real poles (critically damped / Bessel behavior). It provides an absolutely monotonic step response with zero overshoot, ensuring that a step change in light never causes the ADC to overshoot into an artificially higher level."

### Q5: How does your Flash ADC handle the Weber-Fechner Law?
> **Answer:** "The Weber-Fechner Law states that human sensory perception is proportional to the logarithm of stimulus intensity ($S = k \ln I$). If threshold voltages were spaced linearly, the jump from Level 0 to Level 1 would feel enormous, while Levels 6 and 7 would be indistinguishable. We selected an 8-resistor ladder using standard E24 values ($3.9\text{k}, 2.2\text{k}, 1.5\text{k}, 820, 560, 330, 220, 560\ \Omega$) where each threshold is roughly $1.4\times$ to $1.6\times$ the preceding threshold, producing visual levels that appear uniformly spaced to human observers."

### Q6: Derive the formula for your comparator hysteresis.
> **Answer:** "The comparator circuit uses a series input resistor $R_{in} = 10\text{ k}\Omega$ and positive feedback resistor $R_f = 1\text{ M}\Omega$. The output swings between $0\text{ V}$ and $+5\text{ V}$ (via pull-up resistor $R_{pull} = 3.3\text{ k}\Omega$). By applying nodal analysis at the non-inverting node $V_+$:
> $$V_+ = V_{FILT} \cdot \frac{R_f}{R_{in} + R_f} + V_{OUT} \cdot \frac{R_{in}}{R_{in} + R_f}$$
> When $V_{OUT}$ switches between an ideal $0\text{ V}$ and $5\text{ V}$, the switching threshold shifts by:
> $$\Delta V_{hyst} = 5\text{ V} \cdot \frac{R_{in}}{R_{in} + R_f} = 5\text{ V} \cdot \frac{10\text{ k}\Omega}{1\text{ M}\Omega + 10\text{ k}\Omega} \approx 49.5\text{ mV}$$
> The comparator switches when $V_+ = V_{TH}$, so the band sits just above the threshold: turn-on at $\approx 1.01\,V_{TH}$, turn-off about $49\text{ mV}$ lower."
>
> **Follow-up: "Your LTspice run shows 48.9 mV, not 49.5 mV. Why?"**
> "The textbook formula assumes the output is exactly $0\text{ V}$ when LOW and that the pull-up is ideal. Writing the two trip points exactly:
> - Rising input (output LOW at $V_{OL}$): $\;V_{on} = \dfrac{V_{TH}(R_{in}+R_f) - V_{OL}R_{in}}{R_f}$
> - Falling input (output HIGH, fed from $+5\text{ V}$ through $R_p = 3.3\text{ k}\Omega$ in series with $R_f$): $\;V_{off} = \dfrac{V_{TH}(R_{in}+R_f+R_p) - V_{CC}R_{in}}{R_f+R_p}$
>
> Subtracting, and dropping a tiny $V_{TH}$ term ($\leq 0.1\text{ mV}$):
> $$\Delta V \approx R_{in}\left(\frac{V_{CC}}{R_f+R_p} - \frac{V_{OL}}{R_f}\right) = 10\text{k}\left(\frac{5\text{ V}}{1.0033\text{ M}} - \frac{0.15\text{ V}}{1\text{ M}}\right) = 49.8 - 1.5 \approx 48.4\text{ mV}$$
> So the pull-up alone would slightly *raise* the band (to 49.8 mV). The real cause of the drop is that the saturated output transistor of the open-collector LM339 sits at $V_{OL} \approx 0.15\text{ V}$ instead of $0\text{ V}$, which costs about $1.5\text{ mV}$. LTspice reports $48.8$–$48.9\text{ mV}$ because it measures where the output crosses $2.5\text{ V}$, and its comparator model has finite gain (about $0.5\text{ mV}$ more). Every version is about $49\text{ mV}$, far above the $15\text{ mV}$ noise assumed in our hysteresis model (report Fig. 4c), so the conclusion is unchanged."

### Q7: Explain why you don't have a race condition when loading Display 1 in Feature 3.
> **Answer:** "Race conditions occur when a register attempts to read data that is changing on the same clock edge. In our Feature 3 circuit, the sampling registers (`U10/U11`) shift data on the **rising edge** of $CLK\_S$. However, the display load clock $CLK\_DISP$ is gated using $\overline{CLK\_S}$ through `U19`—meaning the display register (`U20/U21`) triggers on the **falling edge** of $CLK\_S$. Data latches exactly half a clock cycle (over $3.5\text{ milliseconds}$) *after* the sampling registers have stabilized, providing a massive timing margin."

### Q8: What happens if an illumination change lasts 29 seconds during a 30-second hold setting?
> **Answer:** "The counter chain counts up to tick 3,959 out of 4,096. At second 29, when the light level returns to its previous value, the XOR difference detector asserts $DIFF = 1$. This immediately asserts $CNT\_CLRn = 0$, clearing all three `74LS161` counters asynchronously back to count 0. The counter never reaches 4,095, $DONE$ remains 0, the display register is never clocked, and Display 1 continues showing the original light level without a single flicker."

### Q9: Explain the mathematical pole-zero cancellation in your CIC filter.
> **Answer:** "Stage 4A is an accumulator running for 16 samples, described by $H_1(z) = \frac{1}{16} \frac{1 - z^{-16}}{1 - z^{-1}}$. Stage 4B is a comb filter operating at the downsampled rate $z' = z^{16}$, described by $H_2(z^{16}) = \frac{1}{16} \frac{1 - z^{-256}}{1 - z^{-16}}$. In the overall cascade:
> $$H(z) = H_1(z) \cdot H_2(z^{16}) = \left(\frac{1}{16} \frac{1 - z^{-16}}{1 - z^{-1}}\right) \cdot \left(\frac{1}{16} \frac{1 - z^{-256}}{1 - z^{-16}}\right) = \frac{1}{256} \frac{1 - z^{-256}}{1 - z^{-1}}$$
> The numerator $(1 - z^{-16})$ of the integrator stage cancels the denominator $(1 - z^{-16})$ of the comb stage, leaving a pure 256-sample rectangular moving average."

### Q10: How does decimation in Stage 4A prevent aliasing in Stage 4B?
> **Answer:** "Stage 4A acts as a digital decimation anti-aliasing filter. Its transfer function has spectral nulls (zeros) located at integer multiples of the decimation frequency:
> $$f_{null} = \frac{k}{16 T_s}$$
> When the sampling rate is decimated by $M = 16$, high-frequency spectral components that would otherwise fold down onto DC coincide exactly with the zeros of the Stage 4A filter. The alias fold-over energy is completely suppressed!"

### Q11: Why did you not use a single 64-sample block averager like other groups?
> **Answer:** "A 64-sample block averager is not a moving average; it is a decimated block integrator. Over a 900-second window, it takes 64 samples and updates the display only once every 900 seconds. For 15 minutes, Display 2 sits completely frozen, appearing broken to observers. Our two-stage CIC architecture updates Display 2 continuously every $T_{avg}/16$ (every $18.75\text{ s}$ to $56\text{ s}$), delivering a genuine, smooth, responsive sliding-window moving average."

### Q12: Why is the 'Steady-State Kalman Filter' proposal with K = 1/8 flawed?
> **Answer:** "Mathematically, fixing Kalman gain $K$ to a constant turns the algorithm into a standard 1st-order IIR Exponential Moving Average: $\hat{x}[n] = \frac{7}{8}\hat{x}[n-1] + \frac{1}{8}z[n]$. Because it is an IIR filter, its impulse response has an infinite exponential tail ($(\frac{7}{8})^n$), meaning ancient light events forever contaminate the current reading. Furthermore, in discrete integer hardware, 6-bit fixed-point arithmetic introduces severe truncation bias, causing the filter to get stuck permanently one level below the true light intensity."

### Q13: How does your two's complement subtractor handle negative numbers?
> **Answer:** "When $X_{new} < X_{old}$, the difference $\Delta = X_{new} - X_{old}$ is negative. `U37` (`74LS83`) computes $X_{new} + \overline{X_{old}} + 1$. Because $X$ is 3 bits wide, differences range from $-7$ to $+7$, requiring a 4-bit signed representation where bit $DD_3$ is the sign bit ($1$ for negative, $0$ for positive). When adding $DD$ to the 8-bit accumulator (`U38/U39`), sign bit $DD_3$ is connected to upper adder inputs $B_1, B_2, B_3, B_4$ of `U39`. This performs mathematical arithmetic sign extension, ensuring negative differences subtract correctly from the running sum."

### Q14: How did you implement unbiased half-LSB rounding in hardware?
> **Answer:** "Dividing an integer sum by 16 via a 4-bit right-shift performs truncation floor division ($\lfloor \Sigma/16 \rfloor$), which introduces a $-0.5$ level bias. By preloading $+8$ into the Stage 4A accumulator (via OR gate `U27`) and presetting bit 3 of the Stage 4B accumulator to $+8$ on reset (via flip-flop `U41` $PRE$), we add half the divisor before dividing. In integer arithmetic:
> $$\lfloor \frac{\Sigma + 8}{16} \rfloor = \text{round}\left(\frac{\Sigma}{16}\right)$$
> This achieves zero-bias rounding with zero additional adder ICs."

### Q15: Why did you use film capacitors instead of electrolytic capacitors in the 555 timers?
> **Answer:** "Electrolytic capacitors have poor tolerances ($\pm 20\%$) and, more critically, high dielectric leakage currents. When charging slowly through high resistances ($100\text{ k}\Omega$ to $1\text{ M}\Omega$), the leakage current approaches the charging current, causing the 555 threshold to drift wildly or fail to trip altogether. We used $1\ \mu\text{F}$ metalized polyester film capacitors, which feature insulation resistances exceeding $10,000\text{ M}\Omega$ and virtually zero leakage, guaranteeing precise, repeatable timing."

### Q16: How do you demonstrate a 15-minute average within an 8-minute video limit?
> **Answer:** "We built hardware Fast-Demo toggle switches ($SW_{301}$ and $SW_{311}$) into the 555 timing networks. When opened, the circuits disconnect the main $1\ \mu\text{F}$ film capacitors and engage $10\text{ nF}$ ceramic capacitors. This speeds up both clock generators by a precise factor of 100. The 30–300s stability hold executes in $0.3\text{–}3\text{ s}$, and the 300–900s moving average executes in $3\text{–}9\text{ s}$, allowing every single feature, transient rejection, and edge case to be demonstrated clearly in under 3 minutes of video."

### Q17: Why are pull-up resistors required between 74LS and 74HC ICs?
> **Answer:** "Low-power Schottky TTL (`74LS`) uses NPN bipolar transistors with an upper pull-up transistor that drops voltage, guaranteeing a high output of only $V_{OH} \approx 2.7\text{ V} - 3.4\text{ V}$. High-speed CMOS (`74HC`) operated at $5\text{ V}$ requires an input voltage of at least $V_{IH} = 0.7 \times V_{CC} = 3.5\text{ V}$ to recognize a valid logic HIGH. Without pull-up resistors, the $3.4\text{ V}$ output lands in the CMOS indeterminate floating region. Adding $4.7\text{ k}\Omega$ pull-up resistors to $+5\text{ V}$ pulls the line all the way to $5\text{ V}$, guaranteeing reliable switching."

### Q18: What is the purpose of decoupling capacitors on digital ICs?
> **Answer:** "When a CMOS or TTL gate switches state, both internal totem-pole transistors turn on simultaneously for a few nanoseconds, creating a momentary dead short across the power rails (called shoot-through current). With 57 ICs switching, this injects high-frequency voltage spikes onto the $+5\text{ V}$ bus, which can falsely trigger flip-flop clock pins. Placing a $100\text{ nF}$ ceramic capacitor directly across pins $V_{CC}$ and $GND$ of every IC provides an instantaneous local reservoir of charge, filtering out switching spikes before they propagate."

### Q19: Why did you design gate-level 7-segment decoders instead of using a 74LS48?
> **Answer:** "The university brief explicitly bans pre-built ICs that render a specified project task. A `74LS48` or `CD4511` is a dedicated BCD-to-7-segment decoder IC. To guarantee $100\%$ compliance with project rules and demonstrate mastery of digital synthesis, we minimized the Boolean logic using Karnaugh maps and built both decoders purely from basic logic gates (`74HC04`, `74HC08`, `74HC32`, `74HC86`). However, if permitted during hardware construction, two `CD4511` ICs can be dropped in to save 12 chips."

### Q20: What happens if there is a complete power blackout or the system is run from a solar panel?
> **Answer:** "Designs that derive their system clock by stepping down $50\text{ Hz}$ AC mains transformers fail completely during grid outages or when powered by DC solar battery banks. Our ALII system is entirely autonomous: its timing is generated internally by low-power 555 astable oscillators and synchronous counter chains. It operates flawlessly from any regulated $+5\text{ V}$ DC power supply, solar microgrid, or USB battery pack."

---

### Q1: Walk me through the entire signal path from photon to Display 2.
> **Answer:** "Photons strike the `GL5528` LDR, modulating its resistance in a voltage divider with $R_{201} = 1\text{ k}\Omega$. The resulting voltage enters a 3rd-order anti-aliasing filter: a passive RC stage ($15.9\text{ Hz}$), an `LM358` isolation buffer, and a 2nd-order Sallen-Key low-pass filter ($1.59\text{ Hz}, Q=0.5$), which attenuates $50\text{ Hz}$ mains flicker by $-70.2\text{ dB}$. The clean DC potential enters a Flash ADC with 7 `LM339` comparators, an 8-resistor logarithmic ladder, and $50\text{ mV}$ Schmitt hysteresis. A gate priority encoder produces 3-bit binary $X_2, X_1, X_0$. For Display 2, Stage 4A accumulates 16 fast samples with a $+8$ preload offset. The resulting sub-average enters Stage 4B—a 16-stage delay line (`6x 74HC595`), a two's-complement subtractor (`74LS83`), and an 8-bit accumulator preset to $+8$. The top 3 bits ($S_6, S_5, S_4$) represent the exact 256-sample rounded moving average, which is decoded by gate logic into segments $a..g$ on Display 2."

### Q2: Why did you not use a Twin-T notch filter for 50 Hz rejection?
> **Answer:** "A Twin-T notch filter has an extremely narrow notch ($Q > 5$). Because standard commercial resistors and capacitors have $5\%$ to $10\%$ component tolerances, the notch frequency easily drifts to $47\text{ Hz}$ or $53\text{ Hz}$, leaving the $50\text{ Hz}$ flicker completely unattenuated. In contrast, our 3rd-order Sallen-Key low-pass filter has a broad $-60\text{ dB/decade}$ transition band starting at $1.59\text{ Hz}$. It guarantees at least $-70.2\text{ dB}$ attenuation across the entire $48\text{ Hz}$ to $52\text{ Hz}$ mains tolerance band, making it immune to component drift."

### Q3: What is the transfer function H(s) of your analog stage, and how did you derive it?
> **Answer:** "Because the `LM358` buffer provides near-infinite input impedance and zero output impedance, the passive RC pre-filter and Sallen-Key filter do not load each other. Their Laplace transfer functions multiply directly:
> $$H(s) = H_{RC}(s) \cdot H_{SK}(s) = \left(\frac{1}{1 + s/\omega_1}\right) \cdot \left(\frac{\omega_c^2}{s^2 + \frac{\omega_c}{Q}s + \omega_c^2}\right)$$
> With $R_1=10\text{ k}\Omega, C_1=1\ \mu\text{F} \rightarrow \omega_1 \approx 100\text{ rad/s}$ ($15.9\text{ Hz}$), and $R=10\text{ k}\Omega, C=10\ \mu\text{F} \rightarrow \omega_c \approx 10\text{ rad/s}$ ($1.59\text{ Hz}$) with $Q = 0.5$."

### Q4: Why is Q = 0.5 chosen for the Sallen-Key stage instead of Butterworth Q = 0.707?
> **Answer:** "A Butterworth filter ($Q = 0.707$) has a maximally flat magnitude response, but exhibits transient overshoot ($\approx 4.3\%$) in the time domain when subjected to a sudden step change in light. $Q = 0.5$ corresponds to two identical real poles (critically damped / Bessel behavior). It provides an absolutely monotonic step response with zero overshoot, ensuring that a step change in light never causes the ADC to overshoot into an artificially higher level."

### Q5: How does your Flash ADC handle the Weber-Fechner Law?
> **Answer:** "The Weber-Fechner Law states that human sensory perception is proportional to the logarithm of stimulus intensity ($S = k \ln I$). If threshold voltages were spaced linearly, the jump from Level 0 to Level 1 would feel enormous, while Levels 6 and 7 would be indistinguishable. We selected an 8-resistor ladder using standard E24 values ($3.9\text{k}, 2.2\text{k}, 1.5\text{k}, 820, 560, 330, 220, 560\ \Omega$) where each threshold is roughly $1.4\times$ to $1.6\times$ the preceding threshold, producing visual levels that appear uniformly spaced to human observers."

### Q6: Derive the formula for your comparator hysteresis.
> **Answer:** "The comparator circuit uses a series input resistor $R_{in} = 10\text{ k}\Omega$ and positive feedback resistor $R_f = 1\text{ M}\Omega$. The output swings between $0\text{ V}$ and $+5\text{ V}$ (via pull-up resistor $R_{pull} = 3.3\text{ k}\Omega$). By applying nodal analysis at the non-inverting node $V_+$:
> $$V_+ = V_{FILT} \cdot \frac{R_f}{R_{in} + R_f} + V_{OUT} \cdot \frac{R_{in}}{R_{in} + R_f}$$
> When $V_{OUT}$ switches between an ideal $0\text{ V}$ and $5\text{ V}$, the switching threshold shifts by:
> $$\Delta V_{hyst} = 5\text{ V} \cdot \frac{R_{in}}{R_{in} + R_f} = 5\text{ V} \cdot \frac{10\text{ k}\Omega}{1\text{ M}\Omega + 10\text{ k}\Omega} \approx 49.5\text{ mV}$$
> The comparator switches when $V_+ = V_{TH}$, so the band sits just above the threshold: turn-on at $\approx 1.01\,V_{TH}$, turn-off about $49\text{ mV}$ lower."
>
> **Follow-up: "Your LTspice run shows 48.9 mV, not 49.5 mV. Why?"**
> "The textbook formula assumes the output is exactly $0\text{ V}$ when LOW and that the pull-up is ideal. Writing the two trip points exactly:
> - Rising input (output LOW at $V_{OL}$): $\;V_{on} = \dfrac{V_{TH}(R_{in}+R_f) - V_{OL}R_{in}}{R_f}$
> - Falling input (output HIGH, fed from $+5\text{ V}$ through $R_p = 3.3\text{ k}\Omega$ in series with $R_f$): $\;V_{off} = \dfrac{V_{TH}(R_{in}+R_f+R_p) - V_{CC}R_{in}}{R_f+R_p}$
>
> Subtracting, and dropping a tiny $V_{TH}$ term ($\leq 0.1\text{ mV}$):
> $$\Delta V \approx R_{in}\left(\frac{V_{CC}}{R_f+R_p} - \frac{V_{OL}}{R_f}\right) = 10\text{k}\left(\frac{5\text{ V}}{1.0033\text{ M}} - \frac{0.15\text{ V}}{1\text{ M}}\right) = 49.8 - 1.5 \approx 48.4\text{ mV}$$
> So the pull-up alone would slightly *raise* the band (to 49.8 mV). The real cause of the drop is that the saturated output transistor of the open-collector LM339 sits at $V_{OL} \approx 0.15\text{ V}$ instead of $0\text{ V}$, which costs about $1.5\text{ mV}$. LTspice reports $48.8$–$48.9\text{ mV}$ because it measures where the output crosses $2.5\text{ V}$, and its comparator model has finite gain (about $0.5\text{ mV}$ more). Every version is about $49\text{ mV}$, far above the $15\text{ mV}$ noise assumed in our hysteresis model (report Fig. 4c), so the conclusion is unchanged."

### Q7: Explain why you don't have a race condition when loading Display 1 in Feature 3.
> **Answer:** "Race conditions occur when a register attempts to read data that is changing on the same clock edge. In our Feature 3 circuit, the sampling registers (`U10/U11`) shift data on the **rising edge** of $CLK\_S$. However, the display load clock $CLK\_DISP$ is gated using $\overline{CLK\_S}$ through `U19`—meaning the display register (`U20/U21`) triggers on the **falling edge** of $CLK\_S$. Data latches exactly half a clock cycle (over $3.5\text{ milliseconds}$) *after* the sampling registers have stabilized, providing a massive timing margin."

### Q8: What happens if an illumination change lasts 29 seconds during a 30-second hold setting?
> **Answer:** "The counter chain counts up to tick 3,959 out of 4,096. At second 29, when the light level returns to its previous value, the XOR difference detector asserts $DIFF = 1$. This immediately asserts $CNT\_CLRn = 0$, clearing all three `74LS161` counters asynchronously back to count 0. The counter never reaches 4,095, $DONE$ remains 0, the display register is never clocked, and Display 1 continues showing the original light level without a single flicker."

### Q9: Explain the mathematical pole-zero cancellation in your CIC filter.
> **Answer:** "Stage 4A is an accumulator running for 16 samples, described by $H_1(z) = \frac{1}{16} \frac{1 - z^{-16}}{1 - z^{-1}}$. Stage 4B is a comb filter operating at the downsampled rate $z' = z^{16}$, described by $H_2(z^{16}) = \frac{1}{16} \frac{1 - z^{-256}}{1 - z^{-16}}$. In the overall cascade:
> $$H(z) = H_1(z) \cdot H_2(z^{16}) = \left(\frac{1}{16} \frac{1 - z^{-16}}{1 - z^{-1}}\right) \cdot \left(\frac{1}{16} \frac{1 - z^{-256}}{1 - z^{-16}}\right) = \frac{1}{256} \frac{1 - z^{-256}}{1 - z^{-1}}$$
> The numerator $(1 - z^{-16})$ of the integrator stage cancels the denominator $(1 - z^{-16})$ of the comb stage, leaving a pure 256-sample rectangular moving average."

### Q10: How does decimation in Stage 4A prevent aliasing in Stage 4B?
> **Answer:** "Stage 4A acts as a digital decimation anti-aliasing filter. Its transfer function has spectral nulls (zeros) located at integer multiples of the decimation frequency:
> $$f_{null} = \frac{k}{16 T_s}$$
> When the sampling rate is decimated by $M = 16$, high-frequency spectral components that would otherwise fold down onto DC coincide exactly with the zeros of the Stage 4A filter. The alias fold-over energy is completely suppressed!"

### Q11: Why did you not use a single 64-sample block averager like other groups?
> **Answer:** "A 64-sample block averager is not a moving average; it is a decimated block integrator. Over a 900-second window, it takes 64 samples and updates the display only once every 900 seconds. For 15 minutes, Display 2 sits completely frozen, appearing broken to observers. Our two-stage CIC architecture updates Display 2 continuously every $T_{avg}/16$ (every $18.75\text{ s}$ to $56\text{ s}$), delivering a genuine, smooth, responsive sliding-window moving average."

### Q12: Why is the 'Steady-State Kalman Filter' proposal with K = 1/8 flawed?
> **Answer:** "Mathematically, fixing Kalman gain $K$ to a constant turns the algorithm into a standard 1st-order IIR Exponential Moving Average: $\hat{x}[n] = \frac{7}{8}\hat{x}[n-1] + \frac{1}{8}z[n]$. Because it is an IIR filter, its impulse response has an infinite exponential tail ($(\frac{7}{8})^n$), meaning ancient light events forever contaminate the current reading. Furthermore, in discrete integer hardware, 6-bit fixed-point arithmetic introduces severe truncation bias, causing the filter to get stuck permanently one level below the true light intensity."

### Q13: How does your two's complement subtractor handle negative numbers?
> **Answer:** "When $X_{new} < X_{old}$, the difference $\Delta = X_{new} - X_{old}$ is negative. `U37` (`74LS83`) computes $X_{new} + \overline{X_{old}} + 1$. Because $X$ is 3 bits wide, differences range from $-7$ to $+7$, requiring a 4-bit signed representation where bit $DD_3$ is the sign bit ($1$ for negative, $0$ for positive). When adding $DD$ to the 8-bit accumulator (`U38/U39`), sign bit $DD_3$ is connected to upper adder inputs $B_1, B_2, B_3, B_4$ of `U39`. This performs mathematical arithmetic sign extension, ensuring negative differences subtract correctly from the running sum."

### Q14: How did you implement unbiased half-LSB rounding in hardware?
> **Answer:** "Dividing an integer sum by 16 via a 4-bit right-shift performs truncation floor division ($\lfloor \Sigma/16 \rfloor$), which introduces a $-0.5$ level bias. By preloading $+8$ into the Stage 4A accumulator (via OR gate `U27`) and presetting bit 3 of the Stage 4B accumulator to $+8$ on reset (via flip-flop `U41` $PRE$), we add half the divisor before dividing. In integer arithmetic:
> $$\lfloor \frac{\Sigma + 8}{16} \rfloor = \text{round}\left(\frac{\Sigma}{16}\right)$$
> This achieves zero-bias rounding with zero additional adder ICs."

### Q15: Why did you use film capacitors instead of electrolytic capacitors in the 555 timers?
> **Answer:** "Electrolytic capacitors have poor tolerances ($\pm 20\%$) and, more critically, high dielectric leakage currents. When charging slowly through high resistances ($100\text{ k}\Omega$ to $1\text{ M}\Omega$), the leakage current approaches the charging current, causing the 555 threshold to drift wildly or fail to trip altogether. We used $1\ \mu\text{F}$ metalized polyester film capacitors, which feature insulation resistances exceeding $10,000\text{ M}\Omega$ and virtually zero leakage, guaranteeing precise, repeatable timing."

### Q16: How do you demonstrate a 15-minute average within an 8-minute video limit?
> **Answer:** "We built hardware Fast-Demo toggle switches ($SW_{301}$ and $SW_{311}$) into the 555 timing networks. When opened, the circuits disconnect the main $1\ \mu\text{F}$ film capacitors and engage $10\text{ nF}$ ceramic capacitors. This speeds up both clock generators by a precise factor of 100. The 30–300s stability hold executes in $0.3\text{–}3\text{ s}$, and the 300–900s moving average executes in $3\text{–}9\text{ s}$, allowing every single feature, transient rejection, and edge case to be demonstrated clearly in under 3 minutes of video."

### Q17: Why are pull-up resistors required between 74LS and 74HC ICs?
> **Answer:** "Low-power Schottky TTL (`74LS`) uses NPN bipolar transistors with an upper pull-up transistor that drops voltage, guaranteeing a high output of only $V_{OH} \approx 2.7\text{ V} - 3.4\text{ V}$. High-speed CMOS (`74HC`) operated at $5\text{ V}$ requires an input voltage of at least $V_{IH} = 0.7 \times V_{CC} = 3.5\text{ V}$ to recognize a valid logic HIGH. Without pull-up resistors, the $3.4\text{ V}$ output lands in the CMOS indeterminate floating region. Adding $4.7\text{ k}\Omega$ pull-up resistors to $+5\text{ V}$ pulls the line all the way to $5\text{ V}$, guaranteeing reliable switching."

### Q18: What is the purpose of decoupling capacitors on digital ICs?
> **Answer:** "When a CMOS or TTL gate switches state, both internal totem-pole transistors turn on simultaneously for a few nanoseconds, creating a momentary dead short across the power rails (called shoot-through current). With 57 ICs switching, this injects high-frequency voltage spikes onto the $+5\text{ V}$ bus, which can falsely trigger flip-flop clock pins. Placing a $100\text{ nF}$ ceramic capacitor directly across pins $V_{CC}$ and $GND$ of every IC provides an instantaneous local reservoir of charge, filtering out switching spikes before they propagate."

### Q19: Why did you design gate-level 7-segment decoders instead of using a 74LS48?
> **Answer:** "The university brief explicitly bans pre-built ICs that render a specified project task. A `74LS48` or `CD4511` is a dedicated BCD-to-7-segment decoder IC. To guarantee $100\%$ compliance with project rules and demonstrate mastery of digital synthesis, we minimized the Boolean logic using Karnaugh maps and built both decoders purely from basic logic gates (`74HC04`, `74HC08`, `74HC32`, `74HC86`). However, if permitted during hardware construction, two `CD4511` ICs can be dropped in to save 12 chips."

### Q20: What happens if there is a complete power blackout or the system is run from a solar panel?
> **Answer:** "Designs that derive their system clock by stepping down $50\text{ Hz}$ AC mains transformers fail completely during grid outages or when powered by DC solar battery banks. Our ALII system is entirely autonomous: its timing is generated internally by low-power 555 astable oscillators and synchronous counter chains. It operates flawlessly from any regulated $+5\text{ V}$ DC power supply, solar microgrid, or USB battery pack."
