
import math
import time
from fractions import Fraction

import numpy as np

from qiskit import QuantumCircuit, transpile
from qiskit.circuit.library import UnitaryGate, ZGate
from qiskit_aer import AerSimulator
from qiskit.primitives import StatevectorSampler
from qiskit.quantum_info import Statevector


# =====================================================
# 1. INVERSE QUANTUM FOURIER TRANSFORM
# =====================================================

def inverse_qft(qc, qubits):

    n = len(qubits)

    for i in range(n // 2):
        qc.swap(
            qubits[i],
            qubits[n - i - 1]
        )

    for j in reversed(range(n)):

        for k in reversed(range(j + 1, n)):

            angle = -math.pi / (2 ** (k - j))

            qc.cp(
                angle,
                qubits[k],
                qubits[j]
            )

        qc.h(qubits[j])


# =====================================================
# 2. MODULAR MULTIPLICATION UNITARY
# =====================================================

def modular_multiplication_unitary(a, N):

    n = math.ceil(math.log2(N))
    dimension = 2 ** n

    matrix = np.zeros(
        (dimension, dimension),
        dtype=complex
    )

    for x in range(dimension):

        if x < N:
            y = (a * x) % N
        else:
            y = x

        matrix[y, x] = 1

    return UnitaryGate(
        matrix,
        label=f"Multiply {a} mod {N}"
    )


# =====================================================
# 3. BUILD SHOR QUANTUM CIRCUIT
# =====================================================

def build_shor_circuit(N=15, a=2):

    if N < 3:
        raise ValueError("N must be at least 3")

    if math.gcd(a, N) != 1:
        raise ValueError("a and N must be coprime")

    target_count = math.ceil(math.log2(N))

    control_count = 2 * target_count

    qc = QuantumCircuit(
        control_count + target_count,
        control_count
    )

    control = list(range(control_count))

    target = list(
        range(
            control_count,
            control_count + target_count
        )
    )

    # Initialize target register to |1>
    qc.x(target[0])

    # Superposition
    qc.h(control)

    # Controlled modular exponentiation
    for j in range(control_count):

        power = pow(
            a,
            2 ** j,
            N
        )

        U = modular_multiplication_unitary(
            power,
            N
        )

        controlled_U = U.control(1)

        qc.append(
            controlled_U,
            [control[j]] + target
        )

    # Inverse QFT
    inverse_qft(
        qc,
        control
    )

    # Measurement
    qc.measure(
        control,
        control
    )

    return qc


# =====================================================
# 4. SHOR CLASSICAL POST-PROCESSING
# =====================================================

def recover_factors(N, a, counts):

    control_count = 2 * math.ceil(math.log2(N))

    for bitstring, frequency in sorted(
        counts.items(),
        key=lambda item: item[1],
        reverse=True
    ):

        measured = int(
            bitstring.replace(" ", ""),
            2
        )

        phase = measured / (2 ** control_count)

        if phase == 0:
            continue

        fraction = Fraction(
            phase
        ).limit_denominator(N)

        denominator = fraction.denominator

        # Try multiples of the estimated denominator
        for multiplier in range(1, N + 1):

            r = denominator * multiplier

            if pow(a, r, N) != 1:
                continue

            if r % 2 != 0:
                continue

            x = pow(
                a,
                r // 2,
                N
            )

            if x == 1 or x == N - 1:
                continue

            p = math.gcd(
                x - 1,
                N
            )

            q = math.gcd(
                x + 1,
                N
            )

            if 1 < p < N and 1 < q < N:

                return {
                    "p": p,
                    "q": q,
                    "order": r,
                    "phase": phase,
                    "frequency": frequency,
                    "bitstring": bitstring
                }

    return None


# =====================================================
# 5. EXECUTE SHOR
# =====================================================

def run_shor(N=15, a=2, shots=2048):

    circuit = build_shor_circuit(
        N,
        a
    )

    backend = AerSimulator()

    compiled = transpile(
        circuit,
        backend,
        optimization_level=0
    )

    start = time.perf_counter()

    result = backend.run(
        compiled,
        shots=shots
    ).result()

    elapsed = time.perf_counter() - start

    counts = result.get_counts()

    factors = recover_factors(
        N,
        a,
        counts
    )

    return {
        "circuit": circuit,
        "compiled_circuit": compiled,
        "counts": counts,
        "factors": factors,
        "time": elapsed
    }



# =====================================================
# 6. PRINT STATEVECTOR AMPLITUDES
# =====================================================

def print_state_amplitudes(label, qc_without_measure):

    sv = Statevector.from_instruction(qc_without_measure)

    data = sv.data
    num_qubits = qc_without_measure.num_qubits

    terms = []

    idx = 0

    while idx < len(data):

        amp = data[idx]

        real_val = round(float(amp.real), 4)
        imag_val = round(float(amp.imag), 4)

        if abs(real_val) > 1e-6 or abs(imag_val) > 1e-6:

            bitstring = format(
                idx,
                f"0{num_qubits}b"
            )

            if abs(imag_val) <= 1e-6:

                terms.append(
                    f"({real_val:+.4f})|{bitstring}>"
                )

            else:

                terms.append(
                    f"({real_val:+.4f}{imag_val:+.4f}j)|{bitstring}>"
                )

        idx += 1

    print(
        f"{label}: " + "  ".join(terms)
    )

    return terms


# =====================================================
# 7. GROVER PHASE ORACLE
# =====================================================

def build_phase_oracle_10(qc):

    # Mark target |10> on data qubits (q1, q0)

    qc.x(0)

    qc.cz(1, 0)

    qc.x(0)


# =====================================================
# 8. ZERO REFLECTION U0
# =====================================================

def build_zero_reflection_u0(qc):

    # Flip the phase of |00>

    qc.x(0)
    qc.x(1)

    qc.cz(1, 0)

    qc.x(1)
    qc.x(0)


# =====================================================
# 9. EXECUTE GROVER ALGORITHM
# =====================================================

def run_grover(shots=1024):

    # Fixed configuration

    n_data = 2
    n_total = 3

    target = "10"

    num_states = 2 ** n_data

    if shots <= 0:
        raise ValueError("Shots must be positive")

    # Calculate iterations

    iterations = math.floor(
        (math.pi / 4.0) * math.sqrt(num_states)
    )

    print(
        f"N = {num_states}, "
        f"target = '{target}', "
        f"optimal iterations k = {iterations}\n"
    )

    # Create circuit

    qc = QuantumCircuit(
        n_total,
        n_data
    )

    stages = {}

    # -------------------------------------------------
    # PSI 1: INITIAL STATE
    # -------------------------------------------------

    qc.x(2)

    stages["psi_1"] = print_state_amplitudes(
        "|psi_1> (init |00>|1>)",
        qc
    )

    # -------------------------------------------------
    # PSI 2: HADAMARD SUPERPOSITION
    # -------------------------------------------------

    i = 0

    while i < n_total:

        qc.h(i)

        i += 1

    stages["psi_2"] = print_state_amplitudes(
        "|psi_2> (after H^3)",
        qc
    )

    # -------------------------------------------------
    # GROVER ITERATIONS
    # -------------------------------------------------

    step = 0

    while step < iterations:

        # PSI 3: PHASE ORACLE

        build_phase_oracle_10(qc)

        stages["psi_3"] = print_state_amplitudes(
            "|psi_3> (after U_f)",
            qc
        )

        # PSI 4: FIRST HADAMARD LAYER

        qc.h(0)
        qc.h(1)

        stages["psi_4"] = print_state_amplitudes(
            "|psi_4> (after H^2)",
            qc
        )

        # PSI 5: ZERO REFLECTION

        build_zero_reflection_u0(qc)

        stages["psi_5"] = print_state_amplitudes(
            "|psi_5> (after U_0)",
            qc
        )

        # PSI 6: FINAL HADAMARD LAYER

        qc.h(0)
        qc.h(1)

        stages["psi_6"] = print_state_amplitudes(
            "|psi_6> (after final H^2)",
            qc
        )

        step += 1

    # -------------------------------------------------
    # THEORETICAL SUCCESS PROBABILITY
    # -------------------------------------------------

    theta = math.asin(
        math.sqrt(1 / num_states)
    )

    theoretical_probability = (
        math.sin((2 * iterations + 1) * theta) ** 2
    )

    # -------------------------------------------------
    # CIRCUIT DIAGRAM
    # -------------------------------------------------

    print("\nCircuit diagram:")

    print(
        qc.draw(output="text")
    )

    # -------------------------------------------------
    # MEASUREMENT
    # -------------------------------------------------

    qc_meas = qc.copy()

    qc_meas.measure(0, 0)
    qc_meas.measure(1, 1)

    # -------------------------------------------------
    # STATEVECTOR SAMPLER
    # -------------------------------------------------

    sampler = StatevectorSampler(
        seed=42
    )

    start = time.perf_counter()

    job = sampler.run(
        [qc_meas],
        shots=shots
    )

    result = job.result()[0]

    counts = result.data.c.get_counts()

    elapsed = time.perf_counter() - start

    # -------------------------------------------------
    # MEASURED SUCCESS PROBABILITY
    # -------------------------------------------------

    measured_probability = (
        counts.get(target, 0) / shots
    )

    # -------------------------------------------------
    # RETURN RESULTS TO STREAMLIT
    # -------------------------------------------------

    return {

        "circuit": qc_meas,

        "compiled_circuit": qc_meas,

        "unmeasured_circuit": qc,

        "counts": counts,

        "iterations": iterations,

        "marked_state": target,

        "shots": shots,

        "stages": stages,

        "theoretical_probability": theoretical_probability,

        "measured_probability": measured_probability,

        "time": elapsed
    }
# =====================================================
# 10. CIRCUIT RESOURCE ANALYSIS
# =====================================================

def circuit_analysis(circuit):

    backend = AerSimulator()

    compiled = transpile(
        circuit,
        backend,
        optimization_level=0
    )

    return {
        "qubits": circuit.num_qubits,
        "depth": compiled.depth(),
        "total_gates": compiled.size(),
        "gate_counts": dict(compiled.count_ops())
    }