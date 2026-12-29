def find_line(lines, needle):
    for i, line in enumerate(lines):
        if needle in line:
            return i + 1
    return 0
