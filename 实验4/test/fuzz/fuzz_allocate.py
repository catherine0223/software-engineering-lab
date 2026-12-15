import sys
import atheris

with atheris.instrument_imports():
    from sharedledger.entries import allocate_evenly


@atheris.instrument_func
def TestOneInput(data):
    if len(data) < 3:
        return

    amount = int.from_bytes(data[:2], "little") + 1
    member_count = data[2] % 10 + 1
    members = list(range(1, member_count + 1))

    result = allocate_evenly(amount, members)

    total = sum(share for _, share in result)

    assert total == amount, (
        f"Amount conservation violated! "
        f"amount={amount}, "
        f"members={member_count}, "
        f"result={result}, "
        f"total={total}"
    )


if __name__ == "__main__":
    atheris.Setup(sys.argv, TestOneInput)
    atheris.Fuzz()
