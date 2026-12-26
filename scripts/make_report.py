from pathlib import Path
import csv
from reportlab.pdfgen import canvas
from reportlab.lib.colors import HexColor
from reportlab.lib.pagesizes import A4

root = Path(__file__).resolve().parents[1]
url = "https://github.com/samaelqadi/c-cpp-function-profiler"
c = canvas.Canvas(str(root / "report.pdf"), pagesize=A4)
W,H = A4
c.setTitle("C/C++ Function Profiler")
navy = HexColor("#17324a")
grey = HexColor("#425466")
def line(y, text, size=11, color=grey, font="Helvetica"):
    c.setFont(font,size); c.setFillColor(color); c.drawString(46,y,text)
def heading(y, text):
    line(y,text,15,navy,"Helvetica-Bold")
def block(y, lines, size=10):
    for text in lines:
        line(y,text,size,navy,"Courier")
        y -= 15
    return y
def footer(page):
    c.setStrokeColor(HexColor("#d5dee3")); c.line(46,48,W-46,48)
    line(32,"C/C++ Function Profiler",9)
    c.drawRightString(W-46,32,str(page))

line(791,"C/C++ Function Profiler",25,navy,"Helvetica-Bold")
line(765,"Instrumentation and performance measurement project",12)
line(735,"GitHub repository",11,navy,"Helvetica-Bold")
line(717,url,10,HexColor("#1469ad"))
c.linkURL(url,(46,713,W-46,731),relative=0)
heading(682,"1. Project idea")
for y,t in zip([660,644,628,612],[
    "The program measures the time spent inside functions and tracks which function",
    "calls another. A stack stores the active functions. When a function starts, its",
    "name is pushed onto the stack. When it returns, the profiler removes it and",
    "updates the timing information for its full call path."]): line(y,t)
heading(579,"2. Instrumentation")
block(557,["#include \"profiler.h\"","static unsigned square(unsigned n) {","    ENTER();","    unsigned result = n * n;","    EXIT();","    return result;","}"])
line(437,"PROFILE_START() opens the log and PROFILE_FINISH() writes the profile.")
line(421,"Without -DPROFILE, the same macros are disabled for baseline evaluation.")
heading(388,"3. Output files")
line(366,"event_log.txt records ENTER and EXIT, time, depth, caller and callee.")
line(350,"path_profile.txt groups calls by path and reports the count and timing.")
line(334,"Inclusive time is the function's elapsed time including nested function calls.")
line(318,"Self time is inclusive time minus the elapsed time of direct child calls.")
heading(285,"4. Running the project")
block(263,["python scripts/generate_inputs.py","python scripts/evaluate.py --cc gcc --runs 7"])
line(215,"The script builds and tests both examples and saves all outputs in results/.")
line(199,"The README explains GCC setup and how to use the profiler in another program.")
footer(1); c.showPage()
line(791,"Running example and results",23,navy,"Helvetica-Bold")
heading(753,"5. Arithmetic example")
line(731,"Input: 3000 3    (work size and number of repetitions)")
line(715,"Output: "+(root/"results/arithmetic_small/program_output.txt").read_text().strip())
line(691,"First and second both call work, but their call paths are recorded separately.")
with (root/"results/arithmetic_small/path_profile.txt").open() as f:
    rows=list(csv.DictReader(f,delimiter="\t"))
block(665,["Path                          Calls  Total us   Self us"]+
      [f'{r["path"]:29} {int(r["calls"]):5} {float(r["inclusive_us"]):9.3f} {float(r["self_us"]):9.3f}' for r in rows],9)
line(558,"First five rows of the actual event log:",11)
with (root/"results/arithmetic_small/event_log.txt").open() as f:
    events=list(csv.DictReader(f,delimiter="\t"))[:5]
block(538,["Seq   Time us   Event   Depth   Caller   Callee"]+
      [f'{int(r["seq"]):3} {float(r["time_us"]):10.3f}   {r["event"]:5} {r["depth"]:7}   {r["caller"]:7}  {r["callee"]}' for r in events],9)
heading(426,"6. Performance evaluation")
line(404,"Windows, GCC 16.2.0, -O2, seven runs per input. Median process wall time.")
with (root/"results/benchmark.csv").open() as f:
    timing=list(csv.DictReader(f))
block(381,["Input                  Events   Base ms  Profile ms  Overhead"]+
      [f'{r["case"]:21} {r["events"]:>6} {r["base_ms"]:>9} {r["profile_ms"]:>11} {r["overhead_percent"]:>8}%' for r in timing],9)
line(286,"All four cases passed the call count and event order checks. The baseline")
line(270,"and profiled program outputs matched in every run.")
line(246,"Logging adds overhead. Process launch and file writing are included in wall time,")
line(230,"so small workloads can show noisy performance measurements.")
heading(193,"7. Limitations")
line(171,"The profiler is designed for manual, single-threaded instrumentation of simple")
line(155,"functions. Every entry must have a matching exit. Recursion and OOP are outside")
line(139,"this project scope. Timing is approximate because instrumentation also takes time.")
footer(2); c.save()
