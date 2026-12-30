
import random
import time

from qiskit import QuantumCircuit, transpile
from qiskit_aer import AerSimulator


def prepare_qubit(bit, basis):
    """Prepare a BB84 qubit in Z or X basis."""

    qc = QuantumCircuit(1, 1)

    if bit == 1:
        qc.x(0)

    if basis == "X":
        qc.h(0)

    return qc


def measure_qubit(qc, basis):
    """Measure in the selected basis."""

    if basis == "X":
        qc.h(0)

    qc.measure(0, 0)

    return qc


def run_bb84(
    n_bits=128,
    eve_enabled=False,
    eve_fraction=1.0,
    qber_threshold=0.11,
    sample_fraction=0.25,
    seed=42
):

    if n_bits < 2:
        raise ValueError("Use at least 2 bits")

    if not 0 <= eve_fraction <= 1:
        raise ValueError("Eve fraction must be between 0 and 1")

    if not 0 < sample_fraction < 1:
        raise ValueError("Sample fraction must be between 0 and 1")

    rng = random.Random(seed)
    backend = AerSimulator()

    start = time.perf_counter()

    # 1. Alice generates random bits and bases

    alice_bits = [
        rng.randint(0, 1) for _ in range(n_bits)
    ]

    alice_bases = [
        rng.choice(["Z", "X"]) for _ in range(n_bits)
    ]

    # 2. Bob independently chooses measurement bases

    bob_bases = [
        rng.choice(["Z", "X"]) for _ in range(n_bits)
    ]

    bob_bits = [None] * n_bits
    eve_bases = [None] * n_bits
    eve_bits = [None] * n_bits

    # 3. Prepare and transmit qubits

    transmitted_circuits = []
    transmitted_indices = []

    for i in range(n_bits):

        qc = prepare_qubit(
            alice_bits[i],
            alice_bases[i]
        )

        intercepted = (
            eve_enabled and rng.random() < eve_fraction
        )

        if intercepted:

            eve_bases[i] = rng.choice(["Z", "X"])

            measure_qubit(
                qc,
                eve_bases[i]
            )

            transmitted_circuits.append(qc)
            transmitted_indices.append(i)

        else:

            measure_qubit(
                qc,
                bob_bases[i]
            )

            transmitted_circuits.append(qc)
            transmitted_indices.append(i)

    # Run first-stage quantum measurements

    compiled = transpile(
        transmitted_circuits,
        backend
    )

    result = backend.run(
        compiled,
        shots=1,
        seed_simulator=seed
    ).result()

    # 4. Process measurements and resend Eve's qubits

    bob_circuits = []
    bob_indices = []

    for position, i in enumerate(transmitted_indices):

        measured = int(
            next(iter(result.get_counts(position)))
        )

        intercepted = eve_bases[i] is not None

        if intercepted:

            eve_bits[i] = measured

            # Eve prepares a new qubit using her measurement

            qc = prepare_qubit(
                measured,
                eve_bases[i]
            )

            measure_qubit(
                qc,
                bob_bases[i]
            )

            bob_circuits.append(qc)
            bob_indices.append(i)

        else:

            bob_bits[i] = measured

    # 5. Bob measures the qubits resent by Eve

    if bob_circuits:

        compiled_bob = transpile(
            bob_circuits,
            backend
        )

        bob_result = backend.run(
            compiled_bob,
            shots=1,
            seed_simulator=seed + 1
        ).result()

        for position, i in enumerate(bob_indices):

            bob_bits[i] = int(
                next(iter(bob_result.get_counts(position)))
            )

    # 6. Basis reconciliation

    matching_indices = [
        i for i in range(n_bits)
        if alice_bases[i] == bob_bases[i]
    ]

    alice_sifted = [
        alice_bits[i] for i in matching_indices
    ]

    bob_sifted = [
        bob_bits[i] for i in matching_indices
    ]

    # 7. Random sample for QBER estimation

    sample_size = max(
        1,
        int(len(matching_indices) * sample_fraction)
    )

    sample_size = min(
        sample_size,
        len(matching_indices)
    )

    sample_positions = set(
        rng.sample(
            range(len(matching_indices)),
            sample_size
        )
    )

    errors = sum(
        alice_sifted[i] != bob_sifted[i]
        for i in sample_positions
    )

    qber = errors / sample_size if sample_size else 0.0

    # 8. Remove disclosed sample bits

    remaining_alice = [
        bit for i, bit in enumerate(alice_sifted)
        if i not in sample_positions
    ]

    remaining_bob = [
        bit for i, bit in enumerate(bob_sifted)
        if i not in sample_positions
    ]

    # 9. Decide whether to accept or abort

    secure = (
        len(matching_indices) > 0
        and qber <= qber_threshold
    )

    # This is a teaching simulation, not a complete
    # cryptographic security proof or production QKD.

    elapsed = time.perf_counter() - start

    return {

        "alice_bits": alice_bits,
        "alice_bases": alice_bases,

        "bob_bases": bob_bases,
        "bob_bits": bob_bits,

        "eve_bases": eve_bases,
        "eve_bits": eve_bits,

        "matching_indices": matching_indices,

        "alice_sifted": alice_sifted,
        "bob_sifted": bob_sifted,

        "sample_size": sample_size,
        "errors": errors,
        "qber": qber,

        "final_alice_bits": remaining_alice,
        "final_bob_bits": remaining_bob,

        "eve_enabled": eve_enabled,
        "eve_fraction": eve_fraction,

        "secure": secure,
        "time": elapsed
    }
