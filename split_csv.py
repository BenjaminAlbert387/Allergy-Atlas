import csv, sys
csv.field_size_limit(sys.maxsize)
src, size = sys.argv[1], int(sys.argv[2])   # e.g. recipes.csv 100000

with open(src, newline="", encoding="utf-8") as f:
    reader = csv.reader(f)
    header = next(reader)
    part, out, w = 0, None, None
    for i, row in enumerate(reader):
        if i % size == 0:
            if out: out.close()
            part += 1
            out = open(f"{src[:-4]}_part{part}.csv", "w", newline="", encoding="utf-8")
            w = csv.writer(out)
            w.writerow(header)
        w.writerow(row)
    if out: out.close()