import math
import time

import streamlit as st

try:
    import pandas as pd
    import plotly.express as px
except Exception:
    pd = None
    px = None

# Import the real quantum implementations. If Qiskit is unavailable, the
# relevant page reports the error instead of displaying fabricated results.
try:
    from quantum_modules import run_shor, run_grover, circuit_analysis
    QUANTUM_IMPORT_ERROR = None
except Exception as exc:
    run_shor = None
    run_grover = None
    circuit_analysis = None
    QUANTUM_IMPORT_ERROR = str(exc)


# ==========================================
# PAGE CONFIGURATION
# ==========================================

st.set_page_config(
    page_title="Q-Guard",
    page_icon="⚛️",
    layout="wide"
)

st.title("⚛️ Q-GUARD")
st.subheader("Quantum Attack vs Post-Quantum Cryptography")

st.markdown("""
An interactive research simulator demonstrating quantum attacks on
classical cryptography and post-quantum cryptographic defence.
""")

st.warning(
    "Small-scale quantum simulation only. This application does not break "
    "real-world RSA keys. Aer simulations run on a classical computer and "
    "are not executions on physical quantum hardware."
)


# ==========================================
# DISPLAY HELPERS
# ==========================================

def bar_chart(items, title):
    """Display measurement counts as a bar chart."""
    if px is not None and pd is not None:
        df = pd.DataFrame(items, columns=["State", "Frequency"])
        fig = px.bar(df, x="State", y="Frequency", title=title)
        st.plotly_chart(fig, use_container_width=True)
    else:
        st.bar_chart({label: frequency for label, frequency in items})


def line_chart(df_items, x_column, y_columns, title):
    """Display research complexity curves."""
    if px is not None and pd is not None:
        df = pd.DataFrame(df_items)
        fig = px.line(
            df,
            x=x_column,
            y=y_columns,
            markers=True,
            log_y=True,
            title=title
        )
        st.plotly_chart(fig, use_container_width=True)
    else:
        st.line_chart({
            column: [row[column] for row in df_items]
            for column in y_columns
        })


def show_circuit(circuit):
    """Render a Qiskit circuit as text, with a safe fallback."""
    try:
        st.code(circuit.draw(output="text"), language="text")
    except Exception as exc:
        st.error(f"Could not draw this circuit: {exc}")


def show_stage_amplitudes(stages):
    """Show each statevector stage returned by quantum_modules.py."""
    if not stages:
        st.info("No intermediate statevector stages were returned.")
        return

    for stage_name, amplitudes in stages.items():
        with st.expander(str(stage_name), expanded=False):
            if isinstance(amplitudes, (list, tuple)):
                st.code("\n".join(str(item) for item in amplitudes), language="text")
            else:
                st.code(str(amplitudes), language="text")


def show_circuit_resources(circuit):
    """Show circuit metrics when circuit_analysis is available."""
    if circuit_analysis is None:
        st.info("Circuit analysis is unavailable because the Qiskit module did not load.")
        return

    try:
        analysis = circuit_analysis(circuit)
        st.subheader("Quantum Circuit Resources")
        c1, c2, c3 = st.columns(3)
        c1.metric("Qubits", analysis.get("qubits", "—"))
        c2.metric("Circuit depth", analysis.get("depth", "—"))
        c3.metric("Total gates", analysis.get("total_gates", "—"))

        gate_counts = analysis.get("gate_counts")
        if gate_counts:
            with st.expander("View gate counts"):
                st.json(gate_counts)
    except Exception as exc:
        st.warning(f"Circuit resource analysis could not be completed: {exc}")


def quantum_unavailable_message():
    st.error("The real Qiskit implementation could not be imported.")
    if QUANTUM_IMPORT_ERROR:
        st.code(QUANTUM_IMPORT_ERROR)
    st.info(
        "Activate the Linux virtual environment and install the project "
        "requirements before running the quantum simulation."
    )


# ==========================================
# SIDEBAR
# ==========================================

st.sidebar.title("Q-Guard Navigation")

page = st.sidebar.radio(
    "Select Module",
    [
        "Dashboard",
        "Shor's Algorithm",
        "Grover's Algorithm",
        "ML-KEM Defence",
        "Research Analysis"
    ]
)


# ==========================================
# DASHBOARD
# ==========================================

if page == "Dashboard":
    st.header("Project Overview")

    c1, c2, c3 = st.columns(3)
    c1.metric("Quantum Attack", "Shor")
    c2.metric("Quantum Search", "Grover")
    c3.metric("PQC Defence", "ML-KEM")

    st.markdown("### System Architecture")
    st.code("""
                 Q-GUARD
                    |
                Dashboard
                    |
           +--------+--------+
           |                 |
         QISKIT              PQC
           |                 |
          Shor             ML-KEM
         Grover            KeyGen
          QFT              Encaps
          QPE              Decaps
           |                 |
           +--------+--------+
                    |
             Research Analysis
    """)

    st.markdown("### Project Objectives")
    st.markdown("""
    1. Demonstrate small-number factorization with a Qiskit Shor circuit.
    2. Demonstrate Grover amplitude amplification for a two-qubit search.
    3. Execute actual ML-KEM key encapsulation and decapsulation.
    4. Compare quantum circuit resources and cryptographic performance.
    """)

    st.markdown("### Simulation scope")
    st.markdown("""
    - **Shor:** a small-scale period-finding demonstration; not RSA-scale.
    - **Grover:** two data qubits, four possible states, fixed target `10`.
    - **ML-KEM:** uses the installed liboqs implementation when available.
    """)


# ==========================================
# SHOR'S ALGORITHM
# ==========================================

elif page == "Shor's Algorithm":
    st.header("⚛️ Shor's Algorithm")
    st.write("""
    Shor's algorithm uses quantum period finding followed by classical
    post-processing to obtain factors of a composite integer.
    """)

    N = st.selectbox("Select composite number N", [15, 21], index=0)
    a = st.selectbox("Select base a", [2, 7, 11, 13], index=0)
    shots = st.select_slider(
        "Measurement shots",
        options=[256, 512, 1024, 2048, 4096],
        value=2048
    )

    if math.gcd(N, a) != 1:
        st.error("The selected base and modulus must be coprime.")
    elif st.button("🚀 Run Shor Simulation", key="run_shor"):
        if run_shor is None:
            quantum_unavailable_message()
        else:
            try:
                with st.spinner("Executing Shor circuit using Qiskit Aer..."):
                    result = run_shor(N=N, a=a, shots=shots)

                st.success("Shor simulation completed.")
                c1, c2, c3 = st.columns(3)
                c1.metric("Composite number", N)
                c2.metric("Base", a)
                c3.metric("Execution time", f"{result['time']:.4f} s")

                st.subheader("Quantum Measurement Results")
                bar_chart(list(result["counts"].items()),
                          "Quantum Phase Estimation Distribution")

                factors = result.get("factors")
                st.subheader("Classical Post-processing")
                if factors:
                    c1, c2, c3 = st.columns(3)
                    c1.metric("Factor P", factors["p"])
                    c2.metric("Factor Q", factors["q"])
                    c3.metric("Estimated order", factors["order"])
                    st.success(f"{factors['p']} × {factors['q']} = {N}")

                    if "phase" in factors:
                        st.write("Estimated phase:", factors["phase"])
                    if "bitstring" in factors:
                        st.write("Measured state:", factors["bitstring"])
                else:
                    st.warning(
                        "No usable factorization was recovered from this "
                        "measurement run. Try increasing the number of shots."
                    )

                circuit = result.get("circuit")
                if circuit is not None:
                    with st.expander("View Shor quantum circuit"):
                        show_circuit(circuit)
                    show_circuit_resources(circuit)

                st.info(
                    "The circuit demonstrates small-scale quantum order "
                    "finding. Continued fractions and GCD calculations are "
                    "classical post-processing steps."
                )
            except Exception as exc:
                st.error(f"Shor execution error: {exc}")


# ==========================================
# GROVER'S ALGORITHM
# ==========================================

elif page == "Grover's Algorithm":
    st.header("⚛️ Grover's Quantum Search")
    st.write("""
    This demonstration searches a four-element database using two data
    qubits. The marked target is fixed to **`10`**. One Grover iteration
    ideally amplifies the target state to probability 1.
    """)

    c1, c2 = st.columns(2)
    c1.metric("Data qubits", "2")
    c2.metric("Search space", "4 states")

    st.markdown("**Target state:** `|10⟩`")
    st.caption(
        "The circuit also contains an ancilla prepared in |−⟩. "
        "The current direct CZ phase oracle does not use that ancilla; "
        "the search itself is performed by the two data qubits."
    )

    shots = st.select_slider(
        "Measurement shots",
        options=[256, 512, 1024, 2048, 4096, 8192],
        value=1024,
        key="grover_shots"
    )

    if st.button("🚀 Run Grover Search", key="run_grover"):
        if run_grover is None:
            quantum_unavailable_message()
        else:
            try:
                with st.spinner("Running the two-qubit Grover circuit..."):
                    # Current quantum_modules.py uses a fixed two-qubit
                    # search with target state 10; only shots are configurable.
                    result = run_grover(shots=shots)

                st.success("Grover simulation completed.")

                counts = result.get("counts", {})
                target = result.get("marked_state", "10")
                iterations = result.get("iterations", 1)
                total_shots = sum(counts.values())
                measured_probability = (
                    counts.get(target, 0) / total_shots
                    if total_shots else 0.0
                )
                theoretical_probability = result.get(
                    "theoretical_probability", 1.0
                )

                c1, c2, c3, c4 = st.columns(4)
                c1.metric("Search space", "4")
                c2.metric("Grover iterations", iterations)
                c3.metric("Target state", target)
                c4.metric("Execution time",
                          f"{result.get('time', 0):.6f} s")

                st.subheader("Measurement Distribution")
                bar_chart(list(counts.items()),
                          "Grover Measurement Counts")

                st.subheader("Success Probability")
                p1, p2 = st.columns(2)
                p1.metric(
                    "Theoretical probability",
                    f"{theoretical_probability * 100:.2f}%"
                )
                p2.metric(
                    "Measured probability",
                    f"{measured_probability * 100:.2f}%"
                )
                st.caption(
                    f"Measured target outcomes: {counts.get(target, 0)} "
                    f"out of {total_shots} shots."
                )

                st.subheader("Intermediate Quantum States")
                st.write(
                    "The following stages show how the amplitudes change "
                    "during initialization, oracle marking and diffusion."
                )
                show_stage_amplitudes(result.get("stages"))

                circuit = result.get("circuit")
                if circuit is not None:
                    st.subheader("Grover Quantum Circuit")
                    with st.expander("View circuit diagram", expanded=True):
                        show_circuit(circuit)
                    show_circuit_resources(circuit)

                st.info(
                    "For an ideal noiseless two-qubit simulation, one Grover "
                    "iteration marks the target with 100% probability. "
                    "Finite-shot measurements report the observed frequency."
                )

            except TypeError as exc:
                st.error(
                    "The run_grover() function in quantum_modules.py does "
                    "not match the expected interface run_grover(shots=...)."
                )
                st.code(str(exc))
                st.info(
                    "Update the Grover section of quantum_modules.py to the "
                    "fixed two-data-qubit version before running this page."
                )
            except Exception as exc:
                st.error(f"Grover execution error: {exc}")


# ==========================================
# ML-KEM DEFENCE
# ==========================================

elif page == "ML-KEM Defence":
    st.header("🛡️ Post-Quantum Cryptography")
    st.subheader("ML-KEM — Module-Lattice-Based Key Encapsulation")

    st.write("""
    ML-KEM is a standardized post-quantum key encapsulation mechanism.
    It allows two parties to establish the same shared secret over a
    public channel.
    """)

    algorithm = st.selectbox(
        "Choose ML-KEM parameter set",
        ["ML-KEM-512", "ML-KEM-768", "ML-KEM-1024"]
    )

    if st.button("Generate Keys and Execute Key Exchange"):
        try:
            from pqc_module import run_mlkem

            with st.spinner("Executing post-quantum key exchange..."):
                result = run_mlkem(algorithm)

            st.success("ML-KEM execution completed.")

            c1, c2, c3 = st.columns(3)
            c1.metric("Public key", f"{result['public_key_size']} bytes")
            c2.metric("Ciphertext", f"{result['ciphertext_size']} bytes")
            c3.metric("Shared secret", f"{result['secret_size']} bytes")

            st.write("Algorithm:", result["algorithm"])
            st.write("Secret fingerprint:", result["fingerprint"][:24])
            st.metric("Execution time", f"{result['time']:.6f} seconds")

            if result["match"]:
                st.success(
                    "SUCCESS: Both parties generated the same shared secret."
                )
            else:
                st.error("Shared secret verification failed.")

        except Exception as exc:
            st.error(f"ML-KEM error: {exc}")
            st.info(
                "Check that liboqs and the selected ML-KEM algorithm are "
                "installed and enabled in the active Linux environment."
            )


# ==========================================
# RESEARCH ANALYSIS
# ==========================================

elif page == "Research Analysis":
    st.header("📊 Research Analysis")
    st.subheader("Classical vs Quantum Search Complexity")

    qubits = list(range(2, 21))
    classical = [2 ** n for n in qubits]
    quantum = [
        max(1, math.ceil((math.pi / 4) * math.sqrt(2 ** n)))
        for n in qubits
    ]

    df_items = [
        {
            "Qubits": n,
            "Classical Search": classical[index],
            "Grover Search": quantum[index]
        }
        for index, n in enumerate(qubits)
    ]

    line_chart(
        df_items,
        "Qubits",
        ["Classical Search", "Grover Search"],
        "Theoretical Query Complexity"
    )

    st.subheader("Research Findings")
    st.markdown("""
    **1. Shor's algorithm**

    Quantum period finding can enable efficient factorization on a
    sufficiently capable fault-tolerant quantum computer.

    **2. Grover's algorithm**

    Quantum amplitude amplification provides a quadratic improvement
    in unstructured-search query complexity.

    **3. ML-KEM**

    ML-KEM provides post-quantum key encapsulation based on the Module
    Learning With Errors problem.

    **4. Research limitations**

    Small simulator circuits cannot establish the feasibility of
    attacking real-world RSA. Physical quantum hardware introduces
    noise, gate errors and substantial resource constraints.
    """)

    st.info(
        "Theoretical query counts and measured simulator execution times "
        "are different metrics. Grover's quadratic query advantage is not "
        "the same as a guaranteed wall-clock speed-up."
    )


# ==========================================
# FOOTER
# ==========================================

st.divider()
st.caption(
    "Q-GUARD | Qiskit + ML-KEM | Post-Quantum Cryptography Research"
)
