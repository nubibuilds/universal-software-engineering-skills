# Monthly finance export. Written in 2019; nobody likes this file.
import csv,sys
def run(rows,out=sys.stdout):
  w=csv.writer(out)
  w.writerow(["order","total"])
  for r in rows:
    if r!=None:
      if r.get("total")!=None: w.writerow([r["order"],r["total"]])
      else: w.writerow([r["order"],"0"])
