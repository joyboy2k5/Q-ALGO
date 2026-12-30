
import math
import streamlit as st

try:
    import pandas as pd
    import plotly.express as px
except Exception:
    pd = None
    px = None


# ============================================================
# QUANTUM MODULE IMPORTS
# ============================================================

try:
    from quantum_modules import (
        run_shor,
        run_grover,
        run_grover_database,
        circuit_analysis
    )
    QUANTUM_IMPORT_ERROR = None

except Exception as error:
    run_shor = None
    run_grover = None
    run_grover_database = None
    circuit_analysis = None
    QUANTUM_IMPORT_ERROR = str(error)


# ============================================================
# ML-KEM IMPORTS
# ============================================================

try:
    from pqc_module import (
        run_mlkem,
        run_mlkem_encryption
    )
    MLKEM_IMPORT_ERROR = None

except Exception as error:
    run_mlkem = None
    run_mlkem_encryption = None
    MLKEM_IMPORT_ERROR = str(error)


# ============================================================
# BB84 IMPORT
# ============================================================

try:
    from bb84module import run_bb84
    BB84_IMPORT_ERROR = None

except Exception as error:
    run_bb84 = None
    BB84_IMPORT_ERROR = str(error)


# ============================================================
# PAGE CONFIGURATION
# ============================================================

st.set_page_config(
    page_title="Q-GUARD | Quantum Cryptography Simulator",
    page_icon="🔐",
    layout="wide"
)


# ============================================================
# CUSTOM CSS
# ============================================================

st.markdown("""
<style>
.main {
    background-color: #0e1117;
}

.stApp {
    background-color: #0e1117;
}

h1, h2, h3 {
    color: #55c8ff;
}

.metric-card {
    background-color: #1c2333;
    padding: 15px;
    border-radius: 12px;
    text-align: center;
}

.subtitle {
    color: #aab6c5;
    font-size: 16px;
}

.footer {
    text-align: center;
    color: #8b98a8;
    padding: 20px;
}
</style>
""", unsafe_allow_html=True)


# ============================================================
# HELPER FUNCTIONS
# ============================================================

def quantum_unavailable_message():

    st.error("Quantum module is unavailable.")

    if QUANTUM_IMPORT_ERROR:
        st.code(QUANTUM_IMPORT_ERROR)


def show_circuit(circuit):

    try:
        diagram = circuit.draw(
            output="text",
            fold=-1
        )

        st.code(str(diagram), language="text")

    except Exception as error:
        st.warning(f"Unable to display circuit: {error}")


def show_circuit_resources(circuit):

    if circuit_analysis is None:
        return

    try:
        resources = circuit_analysis(circuit)

        st.subheader("Circuit Resource Analysis")

        c1, c2, c3 = st.columns(3)

        c1.metric("Total Qubits", resources["qubits"])
        c2.metric("Circuit Depth", resources["depth"])
        c3.metric("Total Gates", resources["total_gates"])

        gate_counts = resources.get("gate_counts", {})

        if gate_counts:

            st.write("Gate Distribution")

            if pd is not None:

                df = pd.DataFrame(
                    list(gate_counts.items()),
                    columns=["Gate", "Count"]
                )

                st.dataframe(
                    df,
                    use_container_width=True,
                    hide_index=True
                )

            else:
                st.json(gate_counts)

    except Exception as error:
        st.warning(f"Circuit analysis unavailable: {error}")


def bar_chart(data, title):

    if not data:
        st.info("No measurement data available.")
        return

    if pd is not None and px is not None:

        df = pd.DataFrame(
            data,
            columns=["State", "Count"]
        )

        fig = px.bar(
            df,
            x="State",
            y="Count",
            title=title,
            text="Count"
        )

        fig.update_layout(
            template="plotly_dark",
            xaxis_title="Measured State",
            yaxis_title="Frequency"
        )

        st.plotly_chart(
            fig,
            use_container_width=True
        )

    else:
        st.bar_chart(dict(data))


def line_chart(data, title):

    if not data:
        return

    if pd is not None and px is not None:

        df = pd.DataFrame(
            data,
            columns=["Iteration", "Probability"]
        )

        fig = px.line(
            df,
            x="Iteration",
            y="Probability",
            markers=True,
            title=title
        )

        fig.update_layout(template="plotly_dark")

        st.plotly_chart(
            fig,
            use_container_width=True
        )

    else:
        st.line_chart(dict(data))


def show_stage_amplitudes(stages):

    if not stages:
        st.info("No intermediate states available.")
        return

    for label, amplitudes in stages.items():

        st.markdown(f"**{label}**")

        if isinstance(amplitudes, dict):

            for sub_label, values in amplitudes.items():

                st.markdown(f"*{sub_label}*")

                if isinstance(values, list):

                    for value in values:
                        st.code(value)

        elif isinstance(amplitudes, list):

            for value in amplitudes:
                st.code(value)

        else:
            st.write(amplitudes)


# ============================================================
# SIDEBAR NAVIGATION
# ============================================================

st.sidebar.title("🔐 Q-GUARD")

st.sidebar.caption("Quantum Cryptography Simulator")

page = st.sidebar.radio(
    "Navigation",
    [
        "Dashboard",
        "Shor's Algorithm",
        "Grover's Algorithm",
        "ML-KEM Defence",
        "BB84 QuantumShield",
        "Research Analysis"
    ]
)

st.sidebar.divider()

st.sidebar.markdown("""
### Project Modules

- Quantum Factorization
- Quantum Search
- Post-Quantum Cryptography
- Quantum Key Distribution
- Security Analysis
""")

st.sidebar.divider()

st.sidebar.caption(
    "Q-GUARD | Educational Quantum Security Platform"
)


# ============================================================
# 1. DASHBOARD
# ============================================================

if page == "Dashboard":

    st.title("🔐 Q-GUARD")

    st.markdown(
        '<p class="subtitle">A Quantum Cryptography and Post-Quantum '
        'Security Simulation Platform</p>',
        unsafe_allow_html=True
    )

    st.divider()

    st.markdown("## Project Overview")

    st.write("""
    Q-GUARD demonstrates the impact of quantum computing on
    classical cryptography and explores modern quantum-resistant
    security techniques.

    It combines quantum algorithms, post-quantum cryptography
    and quantum key distribution into one interactive platform.
    """)

    st.markdown("## Core Modules")

    col1, col2 = st.columns(2)

    with col1:

        st.markdown("### ⚛️ Shor's Algorithm")

        st.write("""
        Demonstrates quantum order finding and classical
        post-processing to factor small integers.
        """)

        st.markdown("### 🔎 Grover's Algorithm")

        st.write("""
        Demonstrates quantum search using amplitude
        amplification, a phase oracle and an ancilla qubit.
        It also includes a CSV database-index search demonstration.
        """)

        st.markdown("### 🛡️ ML-KEM")

        st.write("""
        Demonstrates post-quantum key encapsulation and
        hybrid message encryption using AES-256-GCM.
        """)

    with col2:

        st.markdown("### 🔑 BB84 QuantumShield")

        st.write("""
        Demonstrates quantum key distribution using photon
        polarization and intercept-resend eavesdropping.
        """)

        st.markdown("### 📊 Research Analysis")

        st.write("""
        Compares classical and quantum search complexity
        and explores quantum security concepts.
        """)

    st.divider()

    st.markdown("## Simulation Scope")

    st.info("""
    - Shor: Configurable small-integer factorization.
    - Grover: Multi-bit and CSV database-index search.
    - ML-KEM: Post-quantum key encapsulation and message encryption.
    - BB84: Virtual quantum key distribution.
    - Eve: Interception and disturbance demonstration.
    """)

    st.markdown("## Technologies Used")

    st.write("""
    Python | Qiskit | Qiskit Aer | Streamlit |
    NumPy | liboqs | ML-KEM | AES-GCM
    """)


# ============================================================
# 2. SHOR'S ALGORITHM
# ============================================================

elif page == "Shor's Algorithm":

    st.title("⚛️ Shor's Algorithm")

    st.write("""
    Shor's algorithm uses quantum order finding followed by
    classical post-processing to identify factors of an integer.
    """)

    st.info("""
    This simulator supports configurable small-integer inputs.
    It demonstrates quantum order finding and classical factor
    recovery. It is not designed for large RSA keys.
    """)

    st.subheader("Input Configuration")

    col1, col2 = st.columns(2)

    with col1:

        N = st.number_input(
            "Number to factor (N)",
            min_value=3,
            max_value=63,
            value=15,
            step=1,
            key="shor_N"
        )

    with col2:

        a = st.number_input(
            "Base (a)",
            min_value=2,
            max_value=max(2, int(N) - 1),
            value=min(2, int(N) - 1),
            step=1,
            key="shor_a"
        )

    shots = st.select_slider(
        "Measurement shots",
        options=[256, 512, 1024, 2048, 4096],
        value=2048,
        key="shor_shots"
    )

    c1, c2, c3 = st.columns(3)

    c1.metric("Input N", int(N))
    c2.metric("Base a", int(a))
    c3.metric("Shots", shots)

    if math.gcd(int(a), int(N)) != 1 and int(N) % 2 != 0:

        st.warning("""
        The selected base and N are not coprime.
        Choose another base for quantum order finding.
        A non-trivial GCD can itself provide a factor.
        """)

    if st.button("🚀 Run Shor Simulation", key="run_shor"):

        if run_shor is None:

            quantum_unavailable_message()

        else:

            try:

                with st.spinner(
                    "Running quantum order finding and factor recovery..."
                ):

                    result = run_shor(
                        N=int(N),
                        a=int(a),
                        shots=shots
                    )

                st.success("Shor simulation completed!")

                st.subheader("Execution Summary")

                c1, c2, c3 = st.columns(3)

                c1.metric("Input N", int(N))

                c2.metric(
                    "Execution Time",
                    f"{result.get('time', 0):.5f} s"
                )

                c3.metric(
                    "Measurement Shots",
                    result.get("shots", shots)
                )

                st.subheader("Quantum Order-Finding Results")

                c1, c2, c3 = st.columns(3)

                base = result.get("base")
                order = result.get("order")
                phase = result.get("phase")

                c1.metric(
                    "Selected Base",
                    base if base is not None else "N/A"
                )

                c2.metric(
                    "Recovered Order",
                    order if order is not None else "N/A"
                )

                c3.metric(
                    "Measured Phase",
                    f"{phase:.6f}" if phase is not None else "N/A"
                )

                counts = result.get("counts", {})

                if counts:

                    bar_chart(
                        list(counts.items()),
                        "Quantum Order-Finding Measurement"
                    )

                else:

                    st.info(
                        "No quantum measurements were required "
                        "for this input's classical preprocessing."
                    )

                st.subheader("Prime Factorization Results")

                factors = result.get("factors")

                if factors:

                    p = factors["p"]
                    q = factors["q"]

                    c1, c2, c3 = st.columns(3)

                    c1.metric("Factor P", p)
                    c2.metric("Factor Q", q)
                    c3.metric("Product", p * q)

                    if p * q == int(N):

                        st.success(
                            f"Successful factorization: "
                            f"{int(N)} = {p} × {q}"
                        )

                    else:

                        st.error(
                            "Returned factors do not multiply to N."
                        )

                    st.markdown("### Factorization Details")

                    st.write(f"**Input number:** {int(N)}")
                    st.write(f"**Prime factors:** {p}, {q}")
                    st.write(f"**Recovered order:** {order}")
                    st.write(f"**Base used:** {base}")

                elif result.get("is_prime"):

                    st.info(
                        f"{int(N)} is prime. "
                        "No non-trivial factorization exists."
                    )

                else:

                    st.warning("""
                    No non-trivial factorization was returned.
                    Try another base or increase the measurement shots.
                    """)

                circuit = result.get("circuit")

                if circuit is not None:

                    with st.expander(
                        "View Shor Quantum Circuit",
                        expanded=False
                    ):

                        show_circuit(circuit)

                    show_circuit_resources(circuit)

                else:

                    st.info(
                        "A quantum circuit was not required "
                        "for this input's classical preprocessing."
                    )

                st.divider()

                st.subheader("Research Observation")

                st.markdown("""
                Shor's algorithm has two major stages:

                1. **Quantum stage:** Estimate the order of
                   modular exponentiation using quantum phase estimation.

                2. **Classical stage:** Use the recovered order
                   and GCD calculations to identify non-trivial factors.

                This implementation uses Qiskit Aer and dense
                modular multiplication matrices. It is intended
                for small educational demonstrations.
                """)

            except Exception as error:

                st.error(f"Shor execution error: {error}")


# ============================================================
# 3. GROVER'S ALGORITHM
# ============================================================

elif page == "Grover's Algorithm":

    st.title("🔎 Grover's Quantum Search")

    st.write("""
    Grover's algorithm searches an unsorted search space using
    amplitude amplification.
    """)

    search_mode = st.radio(
        "Select Search Mode",
        [
            "CSV Database Search",
            "Binary State Search"
        ],
        horizontal=True,
        key="grover_search_mode"
    )

    # ========================================================
    # MODE 1: CSV DATABASE SEARCH
    # ========================================================

    if search_mode == "CSV Database Search":

        st.subheader("📂 CSV Database Search")

        st.write("""
        Upload a CSV dataset, select the column to search,
        and enter the value you want to find.
        """)

        st.info("""
        The dataset rows are represented as indexed search states.
        Grover's algorithm is then simulated over those indices.
        """)

        uploaded_file = st.file_uploader(
            "Upload CSV Dataset",
            type=["csv"],
            key="grover_csv_upload"
        )

        if uploaded_file is not None:

            if pd is None:

                st.error(
                    "Pandas is required for CSV database search."
                )

            else:

                try:

                    df = pd.read_csv(uploaded_file)

                    if df.empty:

                        st.warning("The uploaded CSV is empty.")

                    elif len(df.columns) == 0:

                        st.warning(
                            "The uploaded CSV has no columns."
                        )

                    else:

                        st.success(
                            f"CSV uploaded successfully: "
                            f"{len(df)} records found."
                        )

                        st.subheader("Dataset Preview")

                        st.dataframe(
                            df.head(20),
                            use_container_width=True,
                            hide_index=True
                        )

                        st.write(f"**Total records:** {len(df)}")

                        st.write(
                            f"**Available columns:** "
                            f"{', '.join(map(str, df.columns))}"
                        )

                        st.divider()

                        st.subheader("Search Configuration")

                        col1, col2 = st.columns(2)

                        with col1:

                            search_column = st.selectbox(
                                "Select Column",
                                options=list(df.columns),
                                key="grover_csv_column"
                            )

                        with col2:

                            search_value = st.text_input(
                                "Enter Search Value",
                                placeholder="Example: Priya",
                                key="grover_csv_value"
                            )

                        case_sensitive = st.checkbox(
                            "Case-sensitive search",
                            value=False,
                            key="grover_case_sensitive"
                        )

                        csv_shots = st.select_slider(
                            "Measurement Shots",
                            options=[
                                256,
                                512,
                                1024,
                                2048,
                                4096
                            ],
                            value=1024,
                            key="grover_csv_shots"
                        )

                        c1, c2, c3 = st.columns(3)

                        c1.metric("Database Records", len(df))
                        c2.metric("Search Column", str(search_column))
                        c3.metric("Measurement Shots", csv_shots)

                        if len(df) > 256:

                            st.warning(
                                "The current database-search implementation "
                                "supports a maximum of 256 records."
                            )

                        if st.button(
                            "🚀 Search CSV Using Grover",
                            key="run_grover_database"
                        ):

                            if not search_value.strip():

                                st.warning(
                                    "Please enter a value to search."
                                )

                            elif len(df) > 256:

                                st.error(
                                    "Dataset exceeds the 256-record "
                                    "limit of this implementation."
                                )

                            elif run_grover_database is None:

                                quantum_unavailable_message()

                            else:

                                try:

                                    with st.spinner(
                                        "Searching the uploaded dataset..."
                                    ):

                                        result = run_grover_database(
                                            dataset=df,
                                            search_column=search_column,
                                            search_value=search_value,
                                            shots=csv_shots,
                                            case_sensitive=case_sensitive
                                        )

                                    st.divider()

                                    if not result.get("found", False):

                                        st.error(
                                            f"❌ '{search_value}' is not "
                                            f"present in the uploaded CSV."
                                        )

                                        st.write(
                                            f"**Column searched:** "
                                            f"{search_column}"
                                        )

                                        st.write(
                                            f"**Records checked:** {len(df)}"
                                        )

                                        st.info(
                                            "No matching record was found. "
                                            "Grover's circuit was not executed."
                                        )

                                    else:

                                        st.success(
                                            f"✅ Matching value found: "
                                            f"'{search_value}'"
                                        )

                                        matching_records = result.get(
                                            "matching_records",
                                            []
                                        )

                                        st.subheader(
                                            "Matching Database Records"
                                        )

                                        if matching_records:

                                            matching_df = pd.DataFrame([
                                                {
                                                    "Row Index": item["index"],
                                                    **item["record"]
                                                }
                                                for item in matching_records
                                            ])

                                            st.dataframe(
                                                matching_df,
                                                use_container_width=True,
                                                hide_index=True
                                            )

                                        st.divider()

                                        st.subheader(
                                            "Grover Execution Summary"
                                        )

                                        c1, c2, c3, c4 = st.columns(4)

                                        c1.metric(
                                            "Database Records",
                                            result.get(
                                                "num_records",
                                                len(df)
                                            )
                                        )

                                        c2.metric(
                                            "Search Space",
                                            result.get(
                                                "num_states",
                                                "N/A"
                                            )
                                        )

                                        c3.metric(
                                            "Matching Records",
                                            len(matching_records)
                                        )

                                        c4.metric(
                                            "Grover Iterations",
                                            result.get(
                                                "iterations",
                                                "N/A"
                                            )
                                        )

                                        st.write(
                                            "**Search Column:**",
                                            result.get(
                                                "search_column",
                                                search_column
                                            )
                                        )

                                        st.write(
                                            "**Search Value:**",
                                            result.get(
                                                "search_value",
                                                search_value
                                            )
                                        )

                                        st.write(
                                            "**Matching Indices:**",
                                            result.get(
                                                "matching_indices",
                                                []
                                            )
                                        )

                                        st.write(
                                            "**Execution Time:**",
                                            f"{result.get('time', 0):.6f} seconds"
                                        )

                                        st.subheader(
                                            "Quantum Measurement Distribution"
                                        )

                                        counts = result.get("counts", {})

                                        if counts:

                                            bar_chart(
                                                list(counts.items()),
                                                "Grover Database Search Measurements"
                                            )

                                        else:

                                            st.info(
                                                "No measurement counts available."
                                            )

                                        st.subheader(
                                            "Search Success Probability"
                                        )

                                        measured_probability = result.get(
                                            "measured_probability"
                                        )

                                        theoretical_probability = result.get(
                                            "theoretical_probability"
                                        )

                                        c1, c2 = st.columns(2)

                                        if theoretical_probability is not None:

                                            c1.metric(
                                                "Theoretical Probability",
                                                f"{theoretical_probability * 100:.2f}%"
                                            )

                                        else:

                                            c1.metric(
                                                "Theoretical Probability",
                                                "N/A"
                                            )

                                        if measured_probability is not None:

                                            c2.metric(
                                                "Measured Probability",
                                                f"{measured_probability * 100:.2f}%"
                                            )

                                        else:

                                            c2.metric(
                                                "Measured Probability",
                                                "N/A"
                                            )

                                        measured_records = result.get(
                                            "measured_records",
                                            []
                                        )

                                        if measured_records:

                                            st.subheader(
                                                "Records From Quantum Measurements"
                                            )

                                            measured_df = pd.DataFrame([
                                                {
                                                    "Row Index": item["index"],
                                                    **item["record"]
                                                }
                                                for item in measured_records
                                            ])

                                            st.dataframe(
                                                measured_df,
                                                use_container_width=True,
                                                hide_index=True
                                            )

                                        circuit = result.get("circuit")

                                        if circuit is not None:

                                            with st.expander(
                                                "View Grover Quantum Circuit",
                                                expanded=True
                                            ):

                                                show_circuit(circuit)

                                            show_circuit_resources(circuit)

                                        st.info("""
                                        Research note:

                                        The CSV matching condition is evaluated
                                        classically to identify matching row
                                        indices. These indices are then encoded
                                        into the Grover phase oracle.

                                        This demonstrates amplitude amplification
                                        over database indices. It does not mean
                                        that a quantum computer directly reads
                                        the CSV file or evaluates its contents.
                                        """)

                                except Exception as error:

                                    st.error(
                                        f"Grover database search error: {error}"
                                    )

                except Exception as error:

                    st.error(
                        f"Unable to read CSV file: {error}"
                    )

    # ========================================================
    # MODE 2: ORIGINAL BINARY STATE SEARCH
    # ========================================================

    elif search_mode == "Binary State Search":

        st.subheader("Binary State Search")

        st.write("""
        Search for a target binary state in a quantum search space.
        This retains the original multi-bit Grover implementation.
        """)

        n_data = st.slider(
            "Number of Data Qubits",
            min_value=1,
            max_value=8,
            value=3,
            key="grover_n_data"
        )

        num_states = 2 ** n_data

        default_target = format(
            num_states - 1,
            f"0{n_data}b"
        )

        target = st.text_input(
            "Target Binary State",
            value=default_target,
            max_chars=n_data,
            key=f"grover_target_{n_data}"
        )

        shots = st.select_slider(
            "Measurement Shots",
            options=[
                256,
                512,
                1024,
                2048,
                4096,
                8192
            ],
            value=1024,
            key="grover_shots"
        )

        c1, c2, c3 = st.columns(3)

        c1.metric("Data Qubits", n_data)
        c2.metric("Total Qubits", n_data + 1)
        c3.metric("Search Space", num_states)

        st.markdown(f"**Target state:** `{target}`")

        valid_target = (
            len(target) == n_data
            and all(bit in "01" for bit in target)
        )

        if not valid_target:

            st.error(
                f"Enter exactly {n_data} binary digits."
            )

        if st.button(
            "🚀 Run Grover Search",
            key="run_grover"
        ):

            if not valid_target:

                st.error("Invalid target bitstring.")

            elif run_grover is None:

                quantum_unavailable_message()

            else:

                try:

                    with st.spinner(
                        "Executing multi-bit Grover algorithm..."
                    ):

                        result = run_grover(
                            n_data=n_data,
                            target=target,
                            shots=shots
                        )

                    st.success("Grover simulation completed!")

                    counts = result.get("counts", {})

                    total_shots = sum(counts.values())

                    measured_probability = (
                        counts.get(target, 0) / total_shots
                        if total_shots > 0 else 0
                    )

                    theoretical_probability = result.get(
                        "theoretical_probability",
                        0
                    )

                    st.subheader("Execution Summary")

                    c1, c2, c3, c4 = st.columns(4)

                    c1.metric(
                        "Search Space",
                        result["num_states"]
                    )

                    c2.metric(
                        "Iterations",
                        result["iterations"]
                    )

                    c3.metric(
                        "Target",
                        result["marked_state"]
                    )

                    c4.metric(
                        "Execution Time",
                        f"{result['time']:.6f} s"
                    )

                    st.subheader("Measurement Distribution")

                    bar_chart(
                        list(counts.items()),
                        "Grover Measurement Counts"
                    )

                    st.subheader("Success Probability")

                    c1, c2 = st.columns(2)

                    c1.metric(
                        "Theoretical Probability",
                        f"{theoretical_probability * 100:.2f}%"
                    )

                    c2.metric(
                        "Measured Probability",
                        f"{measured_probability * 100:.2f}%"
                    )

                    st.subheader("Intermediate Quantum States")

                    stages = result.get("stages", {})

                    show_stage_amplitudes(stages)

                    iteration_stages = result.get(
                        "iteration_stages",
                        []
                    )

                    if iteration_stages:

                        st.subheader(
                            "Iteration-wise State Evolution"
                        )

                        for index, iteration in enumerate(
                            iteration_stages,
                            start=1
                        ):

                            with st.expander(
                                f"Grover Iteration {index}"
                            ):

                                show_stage_amplitudes(iteration)

                    circuit = result.get("circuit")

                    if circuit is not None:

                        with st.expander(
                            "View Grover Quantum Circuit",
                            expanded=True
                        ):

                            show_circuit(circuit)

                        show_circuit_resources(circuit)

                    st.info("""
                    The ancilla is prepared in |->.
                    The current phase oracle operates directly
                    on the data qubits.
                    """)

                except Exception as error:

                    st.error(
                        f"Grover execution error: {error}"
                    )


# ============================================================
# 4. ML-KEM DEFENCE
# ============================================================

elif page == "ML-KEM Defence":

    st.title("🛡️ Post-Quantum Cryptography")

    st.write("""
    Q-GUARD demonstrates post-quantum key establishment
    using ML-KEM and hybrid message encryption using AES-256-GCM.
    """)

    st.info("""
    ML-KEM establishes a shared secret. HKDF derives an AES key
    from that secret, and AES-256-GCM encrypts and authenticates
    the actual message.
    """)

    mlkem_mode = st.radio(
        "Select ML-KEM Demonstration",
        [
            "Key Encapsulation",
            "Message Encryption"
        ],
        horizontal=True,
        key="mlkem_mode"
    )

    # ========================================================
    # MODE 1: ORIGINAL KEY ENCAPSULATION
    # ========================================================

    if mlkem_mode == "Key Encapsulation":

        st.subheader("ML-KEM Key Encapsulation")

        st.write("""
        Demonstrates public-key generation, encapsulation,
        decapsulation and shared-secret verification.
        """)

        algorithm = st.selectbox(
            "Select ML-KEM Algorithm",
            [
                "ML-KEM-512",
                "ML-KEM-768",
                "ML-KEM-1024"
            ],
            key="mlkem_algorithm"
        )

        st.markdown("### Key Encapsulation Process")

        st.write("""
        1. Alice generates a public and private key pair.
        2. Bob uses Alice's public key to encapsulate a shared secret.
        3. Alice decapsulates the ciphertext using her private key.
        4. Both parties compare their shared secrets.
        """)

        if st.button(
            "🔐 Run ML-KEM Simulation",
            key="run_mlkem"
        ):

            if run_mlkem is None:

                st.error("ML-KEM module unavailable.")

                if MLKEM_IMPORT_ERROR:
                    st.code(MLKEM_IMPORT_ERROR)

            else:

                try:

                    with st.spinner(
                        "Executing ML-KEM key encapsulation..."
                    ):

                        result = run_mlkem(
                            algorithm=algorithm
                        )

                    st.success("ML-KEM simulation completed!")

                    c1, c2, c3 = st.columns(3)

                    c1.metric(
                        "Public Key Size",
                        f"{result['public_key_size']} bytes"
                    )

                    c2.metric(
                        "Ciphertext Size",
                        f"{result['ciphertext_size']} bytes"
                    )

                    c3.metric(
                        "Secret Size",
                        f"{result['secret_size']} bytes"
                    )

                    st.subheader("Security Verification")

                    if result["match"]:

                        st.success(
                            "Both shared secrets match!"
                        )

                    else:

                        st.error(
                            "Shared secret mismatch!"
                        )

                    st.write(
                        "**Algorithm:**",
                        result["algorithm"]
                    )

                    st.write(
                        "**Shared Secret Fingerprint:**",
                        result["fingerprint"]
                    )

                    st.write(
                        "**Execution Time:**",
                        f"{result['time']:.6f} seconds"
                    )

                except Exception as error:

                    st.error(
                        f"ML-KEM execution error: {error}"
                    )

    # ========================================================
    # MODE 2: MESSAGE ENCRYPTION
    # ========================================================

    elif mlkem_mode == "Message Encryption":

        st.subheader("🔐 Secure Message Encryption")

        st.write("""
        Demonstrate secure message communication between
        Bob (sender) and Alice (receiver).
        """)

        st.markdown("### 1. Bob - Sender")

        message = st.text_area(
            "Enter the message to encrypt",
            placeholder="Enter your confidential message here...",
            height=120,
            key="mlkem_message"
        )

        st.caption(
            "The message will be encrypted using a key derived "
            "from the ML-KEM shared secret."
        )

        encryption_algorithm = st.selectbox(
            "Select ML-KEM Algorithm",
            [
                "ML-KEM-512",
                "ML-KEM-768",
                "ML-KEM-1024"
            ],
            index=0,
            key="mlkem_encryption_algorithm"
        )

        if st.button(
            "🔒 Encrypt and Send Message",
            key="run_mlkem_encryption"
        ):

            if not message.strip():

                st.warning(
                    "Please enter a message before encrypting."
                )

            elif run_mlkem_encryption is None:

                st.error(
                    "ML-KEM message encryption module unavailable."
                )

                if MLKEM_IMPORT_ERROR:
                    st.code(MLKEM_IMPORT_ERROR)

            else:

                try:

                    with st.spinner(
                        "Generating ML-KEM keys and encrypting message..."
                    ):

                        result = run_mlkem_encryption(
                            message=message,
                            algorithm=encryption_algorithm
                        )

                    # Save the result for display after Streamlit reruns.
                    st.session_state["mlkem_message_result"] = result

                    st.success(
                        "Message encrypted and decrypted successfully!"
                    )

                except Exception as error:

                    st.error(
                        f"Message encryption error: {error}"
                    )

                    st.session_state.pop(
                        "mlkem_message_result",
                        None
                    )

        # ----------------------------------------------------
        # DISPLAY ENCRYPTION RESULT
        # ----------------------------------------------------

        result = st.session_state.get(
            "mlkem_message_result"
        )

        if result is not None:

            st.divider()

            st.markdown("### 2. Encryption Details")

            st.write(
                "**Algorithm:**",
                result["algorithm"]
            )

            st.write("**Original plaintext:**")

            st.code(
                result["original_message"],
                language="text"
            )

            st.write("**Encrypted message (Base64):**")

            st.code(
                result["encrypted_message"],
                language="text"
            )

            st.write(
                "**ML-KEM ciphertext (Base64):**"
            )

            st.code(
                result["kem_ciphertext"],
                language="text"
            )

            st.markdown("### 3. Alice - Receiver")

            st.write("""
            Alice uses her private key to decapsulate the
            ML-KEM ciphertext, derives the same AES key,
            and decrypts the encrypted message.
            """)

            st.write("**Decrypted plaintext:**")

            st.code(
                result["decrypted_message"],
                language="text"
            )

            st.divider()

            st.subheader("4. Security Verification")

            c1, c2, c3 = st.columns(3)

            c1.metric(
                "Shared Secret Size",
                f"{result['shared_secret_size']} bytes"
            )

            c2.metric(
                "Encrypted Message Size",
                f"{result['encrypted_message_size']} bytes"
            )

            c3.metric(
                "KEM Ciphertext Size",
                f"{result['kem_ciphertext_size']} bytes"
            )

            if result["shared_secret_match"]:

                st.success(
                    "Alice and Bob derived identical shared secrets."
                )

            else:

                st.error(
                    "Shared secrets do not match!"
                )

            if result["message_match"]:

                st.success(
                    "Original message and decrypted message match!"
                )

            else:

                st.error(
                    "Message verification failed!"
                )

            st.write(
                "**Shared Secret Fingerprint:**",
                result["fingerprint"]
            )

            st.write(
                "**Total Execution Time:**",
                f"{result['time']:.6f} seconds"
            )

            st.divider()

            st.subheader("5. Hybrid Encryption Workflow")

            st.markdown("""
            **Step 1:** Alice generates an ML-KEM key pair.

            **Step 2:** Bob uses Alice's public key to encapsulate
            a shared secret.

            **Step 3:** Both parties derive an AES-256 key using HKDF-SHA256.

            **Step 4:** Bob encrypts the plaintext using AES-256-GCM.

            **Step 5:** Alice decapsulates the ML-KEM ciphertext
            using her private key.

            **Step 6:** Alice derives the same AES key and decrypts
            the encrypted message.
            """)

            st.info("""
            Research note:

            ML-KEM does not directly encrypt the plaintext.
            It establishes a shared secret.

            HKDF derives an AES key from that shared secret,
            and AES-256-GCM provides authenticated message encryption.

            This demonstration performs both sender and receiver
            operations within one Python execution. It is not yet
            a separate-network sender/receiver implementation.
            """)

            if st.button(
                "Clear Encryption Results",
                key="clear_mlkem_results"
            ):

                st.session_state.pop(
                    "mlkem_message_result",
                    None
                )

                st.rerun()


# ============================================================
# 5. BB84 QUANTUMSHIELD
# ============================================================

elif page == "BB84 QuantumShield":

    st.title("🔑 BB84 | QuantumShield")

    st.write("""
    BB84 is a quantum key distribution protocol that uses
    photon polarization to establish a shared secret key.

    This virtual simulation demonstrates the effect of
    eavesdropping on quantum communication.
    """)

    st.subheader("Photon Polarization Encoding")

    if pd is not None:

        polarization_data = {
            "Basis": [
                "Rectilinear (+)",
                "Rectilinear (+)",
                "Diagonal (×)",
                "Diagonal (×)"
            ],
            "Bit": [0, 1, 0, 1],
            "Polarization": [
                "0° (Horizontal)",
                "90° (Vertical)",
                "45°",
                "135°"
            ],
            "State": [
                "|0⟩",
                "|1⟩",
                "|+⟩",
                "|−⟩"
            ]
        }

        st.dataframe(
            pd.DataFrame(polarization_data),
            use_container_width=True,
            hide_index=True
        )

    else:

        st.markdown("""
        | Basis | Bit | Polarization |
        |---|---:|---|
        | Rectilinear (+) | 0 | 0° |
        | Rectilinear (+) | 1 | 90° |
        | Diagonal (×) | 0 | 45° |
        | Diagonal (×) | 1 | 135° |
        """)

    st.subheader("Simulation Configuration")

    eve_enabled = st.checkbox(
        "Enable Eve interception (eavesdropping)",
        value=False,
        key="bb84_eve"
    )

    if eve_enabled:

        st.warning("""
        Eve is enabled. The eavesdropper intercepts and
        resends photons, potentially introducing errors.
        """)

    else:

        st.info(
            "Eve is disabled. Simulating communication without interception."
        )

    if st.button(
        "🚀 Run QuantumShield BB84",
        key="run_bb84"
    ):

        if run_bb84 is None:

            st.error("BB84 module unavailable.")

            if BB84_IMPORT_ERROR:
                st.code(BB84_IMPORT_ERROR)

        else:

            try:

                with st.spinner(
                    "Simulating quantum key distribution..."
                ):

                    result = run_bb84(
                        eve_enabled=eve_enabled
                    )

                st.success("BB84 simulation completed!")

                st.subheader("Communication Results")

                qber = result.get("qber", 0)
                errors = result.get("errors", 0)
                secure = result.get("secure", False)

                c1, c2, c3 = st.columns(3)

                c1.metric(
                    "Quantum Bit Error Rate",
                    f"{qber * 100:.2f}%"
                )

                c2.metric(
                    "Detected Errors",
                    errors
                )

                c3.metric(
                    "Eve",
                    "Enabled" if eve_enabled else "Disabled"
                )

                st.subheader("Security Assessment")

                if secure:

                    st.success(
                        "The simulation marked the communication secure."
                    )

                else:

                    st.error(
                        "The simulation marked the communication insecure."
                    )

                if eve_enabled:

                    st.write("""
                    Eve's interception can disturb the transmitted
                    quantum states. When Alice and Bob compare a
                    sample of their sifted bits, these disturbances
                    may appear as an increased QBER.
                    """)

                else:

                    st.write("""
                    Without interception, the simulation represents
                    ideal quantum communication under its current
                    simplified assumptions.
                    """)

                optional_fields = [
                    "alice_bits",
                    "bob_bits",
                    "alice_bases",
                    "bob_bases",
                    "sifted_key",
                    "matching_bases"
                ]

                for field in optional_fields:

                    value = result.get(field)

                    if value is not None:

                        st.markdown(
                            f"**{field.replace('_', ' ').title()}**"
                        )

                        st.code(str(value))

                st.caption("""
                Educational BB84 simulation. This does not implement
                a physical photon transmission system or provide
                production-grade quantum key distribution.
                """)

            except Exception as error:

                st.error(
                    f"BB84 simulation error: {error}"
                )


# ============================================================
# 6. RESEARCH ANALYSIS
# ============================================================

elif page == "Research Analysis":

    st.title("📊 Research Analysis")

    st.write("""
    This section compares classical and quantum computational
    approaches and explores the theoretical implications of
    quantum algorithms for cryptography.
    """)

    st.subheader("Grover Search Complexity")

    st.write("""
    Classical unstructured search requires O(N) queries
    in the worst case.

    Grover's algorithm requires approximately O(√N)
    oracle queries.
    """)

    search_sizes = [
        4,
        16,
        64,
        256,
        1024,
        4096,
        16384
    ]

    comparison_data = []

    for size in search_sizes:

        comparison_data.append({
            "Search Space": size,
            "Classical Queries": size,
            "Grover Queries": math.sqrt(size)
        })

    if pd is not None and px is not None:

        df = pd.DataFrame(comparison_data)

        fig = px.line(
            df,
            x="Search Space",
            y=[
                "Classical Queries",
                "Grover Queries"
            ],
            markers=True,
            log_x=True,
            log_y=True,
            title="Classical vs Quantum Search Complexity"
        )

        fig.update_layout(template="plotly_dark")

        st.plotly_chart(
            fig,
            use_container_width=True
        )

    else:

        st.table(comparison_data)

    st.divider()

    st.subheader("Quantum Cryptography Comparison")

    comparison = {
        "Algorithm": [
            "Shor",
            "Grover",
            "ML-KEM",
            "BB84"
        ],
        "Purpose": [
            "Integer factorization",
            "Unstructured search",
            "Post-quantum key encapsulation",
            "Quantum key distribution"
        ],
        "Security Relevance": [
            "Threatens RSA and factoring-based cryptography",
            "Provides quadratic search speedup",
            "Designed to resist known quantum attacks",
            "Detects eavesdropping through quantum disturbance"
        ]
    }

    if pd is not None:

        st.dataframe(
            pd.DataFrame(comparison),
            use_container_width=True,
            hide_index=True
        )

    else:

        st.write(comparison)

    st.divider()

    st.subheader("Important Research Observations")

    st.markdown("""
    1. Shor's algorithm demonstrates the potential of quantum
       computing to threaten classical public-key cryptography.

    2. Grover's algorithm provides a quadratic speedup for
       unstructured search.

    3. ML-KEM provides a post-quantum approach to key establishment.

    4. BB84 demonstrates how quantum measurement disturbance
       can help detect eavesdropping.
    """)

    st.warning("""
    The quantum algorithms in this project are simulations.
    Their performance should not be interpreted as the performance
    of a fault-tolerant physical quantum computer.
    """)


# ============================================================
# FOOTER
# ============================================================

st.divider()

st.markdown(
    """
    <div class="footer">
        <b>Q-GUARD</b><br>
        Quantum Cryptography and Post-Quantum Security Simulator<br>
        Educational Research Project
    </div>
    """,
    unsafe_allow_html=True
)
