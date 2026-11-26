# Capture the final screenshots locally

Browser rendering could not be verified in the build environment. The screenshots below remain to be captured on your computer.

1. Open `example_report.html` in Chrome or Edge and capture the overview.
2. Select CPU in the top navigation and capture the metric comparison and a timeline.
3. Select Memory, open one step-by-step trace and capture the frame changes.
4. Select Disk and capture the head movement comparison and one path.
5. Select Deadlock, open the trace and capture the safe sequence.
6. Run `py -m unittest discover -s tests -v` and capture the final test summary.

On Windows, Win+Shift+S opens the screen snipping tool. Save the images in this evidence folder before submitting. Run a new workload with `py main.py --input samples/baseline.json` if you want the screenshots to reflect your own execution.
