def find_line(lines, needle):
    # BUG: 0-based and case-insensitive
    for i, line in enumerate(lines):
        if needle.lower() in line.lower():
            return i
    return -1
