
import math
import random
import time
from fractions import Fraction

import numpy as np

from qiskit import QuantumCircuit, transpile
from qiskit.circuit.library import UnitaryGate, ZGate
from qiskit_aer import AerSimulator
from qiskit.primitives import StatevectorSampler
from qiskit.quantum_info import Statevector


# =============================================================================
# PART A: SHOR'S ALGORITHM
# =============================================================================

def is_prime(n: int) -> bool:

    if n < 2:
        return False

    small_primes = (2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37)

    if n in small_primes:
        return True

    if any(n % p == 0 for p in small_primes):
        return False

    d, s = n - 1, 0

    while d % 2 == 0:
        d //= 2
        s += 1

    for a in small_primes:

        if a >= n:
            continue

        x = pow(a, d, n)

        if x == 1 or x == n - 1:
            continue

        for _ in range(s - 1):

            x = pow(x, 2, n)

            if x == n - 1:
                break

        else:
            return False

    return True


def find_perfect_power(n: int):

    for k in range(2, n.bit_length() + 1):

        lo = 2
        hi = 1 << ((n.bit_length() + k - 1) // k)

        while lo <= hi:

            mid = (lo + hi) // 2
            val = mid ** k

            if val == n:
                return mid

            if val < n:
                lo = mid + 1
            else:
                hi = mid - 1

    return None


def qft_dagger(n):

    qc = QuantumCircuit(n, name="QFT†")

    for q in range(n // 2):
        qc.swap(q, n - q - 1)

    for j in range(n):

        for m in range(j):
            qc.cp(-np.pi / float(2 ** (j - m)), m, j)

        qc.h(j)

    return qc


def controlled_mod_mult_gate(a_pow, N, m):

    dim = 1 << m

    U = np.zeros((2 * dim, 2 * dim), dtype=complex)

    for y in range(dim):
        U[y, y] = 1.0

    for y in range(dim):

        target = (a_pow * y) % N if y < N else y

        U[dim + target, dim + y] = 1.0

    return UnitaryGate(
        U,
        label=f"c-({a_pow} mod {N})"
    )


def build_order_finding_circuit(a, N):

    m = N.bit_length()
    n = 2 * m

    qc = QuantumCircuit(n + m, n)

    qc.h(range(n))
    qc.x(n)

    work_qubits = list(range(n, n + m))

    for j in range(n):

        a_pow = pow(a, 1 << j, N)

        if a_pow != 1:

            gate = controlled_mod_mult_gate(a_pow, N, m)

            qc.append(
                gate,
                work_qubits + [j]
            )

    qc.append(
        qft_dagger(n),
        range(n)
    )

    qc.measure(range(n), range(n))

    return qc


def quantum_order_finding(a, N, sim, return_details=False):

    qc = build_order_finding_circuit(a, N)

    compiled = transpile(
        qc,
        sim,
        optimization_level=0
    )

    bitstring = sim.run(
        compiled,
        shots=1,
        memory=True
    ).result().get_memory()[0]

    phase = int(bitstring.replace(" ", ""), 2) / float(
        1 << (2 * N.bit_length())
    )

    if return_details:

        return {
            "phase": phase,
            "bitstring": bitstring,
            "circuit": qc,
            "compiled_circuit": compiled
        }

    return phase


def shor_find_factor(N, max_attempts=20, initial_a=None):

    if N % 2 == 0:
        return 2

    if is_prime(N):
        return N

    root = find_perfect_power(N)

    if root is not None:
        return root

    sim = AerSimulator(method="statevector")

    for attempt in range(1, max_attempts + 1):

        if attempt == 1 and initial_a is not None:
            a = initial_a
        else:
            a = random.randint(2, N - 1)

        g = math.gcd(a, N)

        if g > 1:
            print(f"[Attempt {attempt}] Lucky GCD: {g}")
            return g

        phase = quantum_order_finding(a, N, sim)

        if phase == 0.0:
            print(f"[Attempt {attempt}] Phase zero. Retrying.")
            continue

        frac = Fraction(phase).limit_denominator(N)

        r = frac.denominator

        print(
            f"[Attempt {attempt}] a={a}, "
            f"phase={phase:.6f}, r={r}"
        )

        if pow(a, r, N) != 1:

            found_multiple = False

            for k in range(2, 6):

                if pow(a, k * r, N) == 1:
                    r *= k
                    found_multiple = True
                    break

            if not found_multiple:
                continue

        if r % 2 != 0:
            continue

        half_pow = pow(a, r // 2, N)

        if half_pow == N - 1:
            continue

        for candidate in (
            math.gcd(half_pow - 1, N),
            math.gcd(half_pow + 1, N)
        ):

            if 1 < candidate < N:
                return candidate

    raise RuntimeError(
        f"Failed to factor {N} in {max_attempts} attempts."
    )


def shor_factorize(N):

    if N < 2:
        return []

    if is_prime(N):
        return [N]

    factor = shor_find_factor(N)

    return sorted(
        shor_factorize(factor) +
        shor_factorize(N // factor)
    )


def run_shor(N=15, a=2, shots=2048):

    if N < 3:
        raise ValueError("N must be at least 3.")

    if shots <= 0:
        raise ValueError("Shots must be positive.")

    if math.gcd(a, N) != 1:
        raise ValueError("a and N must be coprime.")

    start = time.perf_counter()

    sim = AerSimulator(method="statevector")

    details = quantum_order_finding(
        a,
        N,
        sim,
        return_details=True
    )

    factor = shor_find_factor(
        N,
        max_attempts=20,
        initial_a=a
    )

    factors = None

    if 1 < factor < N:

        factors = {
            "p": factor,
            "q": N // factor
        }

    elapsed = time.perf_counter() - start

    return {
        "circuit": details["circuit"],
        "compiled_circuit": details["compiled_circuit"],
        "counts": {details["bitstring"]: 1},
        "factors": factors,
        "phase": details["phase"],
        "time": elapsed
    }


# =============================================================================
# PART B: GROVER'S ALGORITHM
# =============================================================================

# -----------------------------------------------------------------------------
# 1. PRINT STATEVECTOR AMPLITUDES
# -----------------------------------------------------------------------------

def print_state_amplitudes(label, qc_without_measure):

    sv = Statevector.from_instruction(qc_without_measure)

    data = sv.data
    num_qubits = qc_without_measure.num_qubits

    terms = []

    for idx, amp in enumerate(data):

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

    print(f"{label}: " + "  ".join(terms))

    return terms


# -----------------------------------------------------------------------------
# 2. MULTI-CONTROLLED ALL-ONES PHASE FLIP
# -----------------------------------------------------------------------------

def apply_all_ones_phase_flip(qc, data_qubits):

    num_data = len(data_qubits)

    if num_data == 1:

        qc.z(data_qubits[0])
        return

    controls = data_qubits[:-1]
    target = data_qubits[-1]

    mcz = ZGate().control(
        num_ctrl_qubits=num_data - 1
    )

    qc.append(
        mcz,
        controls + [target]
    )


# -----------------------------------------------------------------------------
# 3. SINGLE-TARGET PHASE ORACLE
# -----------------------------------------------------------------------------

def apply_phase_oracle(qc, target_bits, data_qubits):

    num_data = len(data_qubits)

    for idx in range(num_data):

        bit_char = target_bits[num_data - 1 - idx]

        if bit_char == "0":
            qc.x(data_qubits[idx])

    apply_all_ones_phase_flip(
        qc,
        data_qubits
    )

    for idx in range(num_data):

        bit_char = target_bits[num_data - 1 - idx]

        if bit_char == "0":
            qc.x(data_qubits[idx])


# -----------------------------------------------------------------------------
# 4. DATABASE PHASE ORACLE
# -----------------------------------------------------------------------------

def apply_database_oracle(qc, matching_indices, data_qubits):

    num_data = len(data_qubits)

    for index in matching_indices:

        target_bits = format(
            index,
            f"0{num_data}b"
        )

        apply_phase_oracle(
            qc,
            target_bits,
            data_qubits
        )


# -----------------------------------------------------------------------------
# 5. ZERO REFLECTION U0
# -----------------------------------------------------------------------------

def apply_zero_reflection_u0(qc, data_qubits):

    for qubit in data_qubits:
        qc.x(qubit)

    apply_all_ones_phase_flip(
        qc,
        data_qubits
    )

    for qubit in data_qubits:
        qc.x(qubit)


# -----------------------------------------------------------------------------
# 6. HADAMARD LAYER
# -----------------------------------------------------------------------------

def apply_hadamard_layer(qc, qubit_indices):

    for qubit in qubit_indices:
        qc.h(qubit)


# -----------------------------------------------------------------------------
# 7. SHARED GROVER CIRCUIT BUILDER
# -----------------------------------------------------------------------------

def build_grover_circuit(
    n_data,
    matching_indices,
    shots=1024,
    print_stages=True
):

    if not 1 <= n_data <= 8:
        raise ValueError(
            "Data qubits must be between 1 and 8."
        )

    if shots <= 0:
        raise ValueError("Shots must be positive.")

    num_states = 2 ** n_data

    matching_indices = sorted(
        set(int(i) for i in matching_indices)
    )

    if not matching_indices:
        raise ValueError("No matching records found.")

    if any(i < 0 or i >= num_states for i in matching_indices):
        raise ValueError("Invalid matching index.")

    num_marked = len(matching_indices)

    if num_marked >= num_states:
        raise ValueError(
            "All states are marked. Grover amplification is unnecessary."
        )

    start = time.perf_counter()

    n_total = n_data + 1

    ancilla_idx = n_data

    data_qubits = list(range(n_data))

    all_qubits = list(range(n_total))

    # Optimal iteration estimate for M marked states.
    theta = math.asin(
        math.sqrt(num_marked / num_states)
    )

    iterations = max(
        0,
        round(
            math.pi / (4 * theta) - 0.5
        )
    )

    qc = QuantumCircuit(
        n_total,
        n_data
    )

    stages = {}
    iteration_stages = []

    # Initial ancilla preparation.
    qc.x(ancilla_idx)

    if print_stages:

        stages["psi_1"] = print_state_amplitudes(
            "Initial state",
            qc
        )

    # Create uniform superposition.
    apply_hadamard_layer(
        qc,
        all_qubits
    )

    if print_stages:

        stages["psi_2"] = print_state_amplitudes(
            "After Hadamard superposition",
            qc
        )

    # Grover iterations.
    for step in range(iterations):

        current_stages = {}

        # Mark all matching database indices.
        apply_database_oracle(
            qc,
            matching_indices,
            data_qubits
        )

        if print_stages:

            current_stages["after_oracle"] = print_state_amplitudes(
                f"Iteration {step + 1}: After oracle",
                qc
            )

        apply_hadamard_layer(
            qc,
            data_qubits
        )

        if print_stages:

            current_stages["after_first_hadamard"] = print_state_amplitudes(
                f"Iteration {step + 1}: After first Hadamard",
                qc
            )

        apply_zero_reflection_u0(
            qc,
            data_qubits
        )

        if print_stages:

            current_stages["after_zero_reflection"] = print_state_amplitudes(
                f"Iteration {step + 1}: After zero reflection",
                qc
            )

        apply_hadamard_layer(
            qc,
            data_qubits
        )

        if print_stages:

            current_stages["after_diffusion"] = print_state_amplitudes(
                f"Iteration {step + 1}: After diffusion",
                qc
            )

        if print_stages:
            iteration_stages.append(current_stages)

    # Measurement circuit.
    qc_meas = qc.copy()

    for idx in range(n_data):

        qc_meas.measure(
            data_qubits[idx],
            idx
        )

    sampler = StatevectorSampler(seed=42)

    job = sampler.run(
        [qc_meas],
        shots=shots
    )

    result = job.result()[0]

    counts = result.data.c.get_counts()

    elapsed = time.perf_counter() - start

    measured_probability = sum(
        counts.get(
            format(index, f"0{n_data}b"),
            0
        )
        for index in matching_indices
    ) / shots

    theoretical_probability = (
        math.sin(
            (2 * iterations + 1) * theta
        ) ** 2
    )

    return {
        "circuit": qc_meas,
        "compiled_circuit": qc_meas,
        "unmeasured_circuit": qc,
        "counts": counts,
        "iterations": iterations,
        "matching_indices": matching_indices,
        "num_marked": num_marked,
        "shots": shots,
        "stages": stages,
        "iteration_stages": iteration_stages,
        "theoretical_probability": theoretical_probability,
        "measured_probability": measured_probability,
        "time": elapsed,
        "n_data": n_data,
        "n_total": n_total,
        "num_states": num_states
    }


# -----------------------------------------------------------------------------
# 8. ORIGINAL BINARY-TARGET GROVER MODE
# -----------------------------------------------------------------------------

def run_grover(n_data=3, target="101", shots=1024):

    if len(target) != n_data or any(
        bit not in "01" for bit in target
    ):
        raise ValueError(
            "Target must be a binary string matching the number of data qubits."
        )

    target_index = int(target, 2)

    result = build_grover_circuit(
        n_data=n_data,
        matching_indices=[target_index],
        shots=shots
    )

    result["marked_state"] = target

    return result


# -----------------------------------------------------------------------------
# 9. DATABASE-BASED GROVER SEARCH
# -----------------------------------------------------------------------------

def run_grover_database(
    dataset,
    search_column,
    search_value,
    shots=1024,
    case_sensitive=False
):

    """
    Search a dataset using Grover's algorithm.

    dataset:
        List of dictionaries, or a pandas DataFrame.

    search_column:
        Column/key to search.

    search_value:
        Value to find.

    Returns:
        Matching database records, their indices,
        quantum measurement counts and probabilities.
    """

    start = time.perf_counter()

    # Convert pandas DataFrame to records if required.
    if hasattr(dataset, "to_dict"):

        records = dataset.to_dict(
            orient="records"
        )

    else:

        records = list(dataset)

    if not records:
        raise ValueError("Dataset is empty.")

    if search_column not in records[0]:
        raise ValueError(
            f"Column '{search_column}' does not exist."
        )

    if len(records) > 256:
        raise ValueError(
            "This simulator supports a maximum of 256 records."
        )

    if not isinstance(search_value, str):
        search_value = str(search_value)

    if case_sensitive:

        matching_indices = [
            index
            for index, record in enumerate(records)
            if str(record.get(search_column, "")) == search_value
        ]

    else:

        matching_indices = [
            index
            for index, record in enumerate(records)
            if str(record.get(search_column, "")).lower()
            == search_value.lower()
        ]

    if not matching_indices:

        return {
            "found": False,
            "matching_records": [],
            "matching_indices": [],
            "counts": {},
            "num_records": len(records),
            "search_column": search_column,
            "search_value": search_value,
            "time": time.perf_counter() - start
        }

    # Calculate the minimum number of qubits.
    n_data = max(
        1,
        math.ceil(math.log2(len(records)))
    )

    num_states = 2 ** n_data

    if len(matching_indices) >= num_states:
        raise ValueError(
            "Every possible quantum state is marked. "
            "Grover amplification is unnecessary."
        )

    # Build and execute the Grover circuit.
    quantum_result = build_grover_circuit(
        n_data=n_data,
        matching_indices=matching_indices,
        shots=shots
    )

    # Retrieve records using measured quantum indices.
    measured_records = []

    for bitstring, count in quantum_result["counts"].items():

        index = int(bitstring, 2)

        if index < len(records):

            measured_records.append({
                "index": index,
                "bitstring": bitstring,
                "record": records[index],
                "count": count,
                "is_match": index in matching_indices
            })

    measured_matches = [
        item for item in measured_records
        if item["is_match"]
    ]

    elapsed = time.perf_counter() - start

    return {
        **quantum_result,
        "found": True,
        "search_column": search_column,
        "search_value": search_value,
        "num_records": len(records),
        "matching_records": [
            {
                "index": index,
                "record": records[index]
            }
            for index in matching_indices
        ],
        "measured_records": measured_records,
        "measured_matches": measured_matches,
        "matching_indices": matching_indices,
        "time": elapsed
    }


# =============================================================================
# PART C: CIRCUIT RESOURCE ANALYSIS
# =============================================================================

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
