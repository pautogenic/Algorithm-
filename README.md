# Algorithm-
COSC80

# PART 1: Setup and constants - Illorin
  """
PART 1 - SETUP AND CONSTANTS
============================
What this part does:
    Holds every fixed value the program relies on: the program title, the
    width of the Gantt chart, the input limits (min / max) and the names of
    the six scheduling algorithms. Nothing in this file "runs" - it only
    defines values that the other parts import.

Why it is a separate part:
    If the instructor changes a limit (for example, burst time 4-15 becomes
    5-20), you only edit THIS file. No other part needs to be touched.

Used by:  Part 2, Part 3, Part 4, Part 5, Part 6, Part 7
Needs:    nothing (this is the base of the program)

Keep all 7 part files in the SAME folder. Run the program with:
    python part7_outputs_main_loop.py
"""

# ---------------------------------------------------------------------------
# Program title and display settings
# ---------------------------------------------------------------------------

# Shown in the banner at the top of the screen ("- MULTI-LEVEL QUEUE SCHEDULING -")
ALGORITHM = 'MULTI-LEVEL QUEUE'

# Maximum number of characters per line of the Gantt chart. When the chart is
# wider than this, Part 6 wraps it onto the next row so it never breaks in the
# console window.
CHART_WIDTH = 175


# ---------------------------------------------------------------------------
# Input limits  ->  (minimum, maximum)
# A maximum of None means "no upper limit".
# ---------------------------------------------------------------------------
MIN_PROCESSES, MAX_PROCESSES = 5, 15      # how many processes the user may enter
MIN_QUEUES, MAX_QUEUES = 2, 6             # how many queue levels the user may create
MIN_ARRIVAL, MAX_ARRIVAL = 0, 20          # arrival time of a process (ms)
MIN_BURST, MAX_BURST = 4, 15              # burst (CPU) time of a process (ms)
MIN_PRIORITY, MAX_PRIORITY = 1, None      # priority number: 1 or higher, no upper limit
MIN_QUANTUM, MAX_QUANTUM = 2, 8           # Round Robin time quantum (ms)


# ---------------------------------------------------------------------------
# The six algorithms a queue level can use
# These strings are used as labels everywhere, so they are written only once
# here and referenced by name (FCFS, SJF, ...) in the other parts.
# ---------------------------------------------------------------------------
FCFS = 'First Come First Serve'
SJF = 'Shortest Job First'
SRTF = 'Shortest Remaining Time First'
NPP = 'Non-Preemptive Priority'
PP = 'Preemptive Priority'
ROUND_ROBIN = 'Round Robin'

# The order here is the order of the menu the user sees:
# [1] FCFS, [2] SJF, [3] SRTF, [4] NPP, [5] PP, [6] Round Robin
ALGORITHMS = [FCFS, SJF, SRTF, NPP, PP, ROUND_ROBIN]


# ---------------------------------------------------------------------------
# Algorithm groups (sets make "is X in this group?" checks quick and readable)
# ---------------------------------------------------------------------------

# Algorithms that need a priority number for each process.
# Only processes placed in a queue using one of these are asked for a priority.
USES_PRIORITY = {NPP, PP}

# Preemptive: the running process can be taken off the CPU when a new process
# arrives in the SAME queue (e.g. a shorter job under SRTF, a more important
# priority under PP).
PREEMPTIVE = {SRTF, PP}

# Non-preemptive: once a process starts, it keeps the CPU until it finishes
# (it can only be interrupted by a process from a HIGHER queue level).
NON_PREEMPTIVE = {FCFS, SJF, NPP}

# Round Robin is in neither group: it is switched out by its time quantum
# instead, so the simulation handles it separately.
# PART 2: Input validation and queue setup - Mañabo 
# PART 3: Quantum and process input - Geneza
# PART 4: Algorithm pickers - Josh 
# PART 5: Simulation - Paul
# PART 6: Gantt chart - Rhegina
# PART 7: Outputs and main loop - McDaniel
