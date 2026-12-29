def find_line(lines, needle):
    # 1-based line number of first exact, case-sensitive substring match; 0 if absent
    for i, line in enumerate(lines):
        if needle in line:
            return i + 1
    return 0
