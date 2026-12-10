# ===== PART 1: Setup and constants =====
ALGORITHM = 'MULTI-LEVEL QUEUE'
CHART_WIDTH = 175


MIN_PROCESSES, MAX_PROCESSES = 5, 15
MIN_QUEUES, MAX_QUEUES = 2, 6
MIN_ARRIVAL, MAX_ARRIVAL = 0, 20
MIN_BURST, MAX_BURST = 4, 15
MIN_PRIORITY, MAX_PRIORITY = 1, None
MIN_QUANTUM, MAX_QUANTUM = 2, 8

FCFS = 'First Come First Serve'
SJF = 'Shortest Job First'
SRTF = 'Shortest Remaining Time First'
NPP = 'Non-Preemptive Priority'
PP = 'Preemptive Priority'
ROUND_ROBIN = 'Round Robin'
ALGORITHMS = [FCFS, SJF, SRTF, NPP, PP, ROUND_ROBIN]

USES_PRIORITY = {NPP, PP}
PREEMPTIVE = {SRTF, PP}
NON_PREEMPTIVE = {FCFS, SJF, NPP}


# ===== PART 2: Input validation and queue setup =====
# Inputs
def get_int(prompt, minimum=0, maximum=None):
    while True:
        text = input(prompt).strip()
        if text.isascii() and text.isdigit():
            try:
                value = int(text)
            except ValueError:
                value = None
            if value is not None and value >= minimum and (maximum is None or value <= maximum):
                return value
        print('  Invalid input.')


def get_queue_count():
    return get_int(
        'Enter Number of Queue Levels: ',
        minimum=MIN_QUEUES, maximum=MAX_QUEUES)


def get_queues(queue_count):
    print('\nAlgorithms:')
    for no, name in enumerate(ALGORITHMS, 1):
        print(f'  [{no}] {name}')

    queues = []
    for level in range(1, queue_count + 1):
        print(f'\nQueue Level {level}')
        choice = get_int('  Algorithm: ', minimum=1, maximum=len(ALGORITHMS))
        queues.append({
            'level': level,
            'algo': ALGORITHMS[choice - 1],
            'quantum': None,
        })
    return queues


def get_process_count():
    return get_int(
        '\nEnter Number of Processes: ',
        minimum=MIN_PROCESSES, maximum=MAX_PROCESSES)


# ===== PART 3: Quantum and process input =====
def get_quanta(queues):
    for q in queues:
        if q['algo'] == ROUND_ROBIN:
            print(f'\nQueue Level {q["level"]} ({q["algo"]})')
            q['quantum'] = get_int(
                '  Time Quantum: ',
                minimum=MIN_QUANTUM, maximum=MAX_QUANTUM)


def get_processes(count, queues):
    queue_count = len(queues)
    processes = []
    for no in range(1, count + 1):
        print()
        at = get_int(f'Arrival time for process P{no}: ',
                     minimum=MIN_ARRIVAL, maximum=MAX_ARRIVAL)
        bt = get_int(f'Burst time for process P{no}: ',
                     minimum=MIN_BURST, maximum=MAX_BURST)
        queue = get_int(f'Queue level for process P{no}: ',
                        minimum=1, maximum=queue_count)

        priority = None
        if queues[queue - 1]['algo'] in USES_PRIORITY:
            priority = get_int(
                f'Priority number for process P{no}: ',
                minimum=MIN_PRIORITY, maximum=MAX_PRIORITY)

        processes.append({
            'no': no, 'pid': f'P{no}', 'at': at, 'bt': bt,
            'queue': queue, 'pri': priority, 'left': bt,
        })
    return processes


# ===== PART 4: Algorithm pickers =====
# FCFS
def pick_fcfs(ready):
    return min(ready, key=lambda p: (p['at'], p['no']))


# SJF
def pick_sjf(ready):
    return min(ready, key=lambda p: (p['bt'], p['at'], p['no']))


# SRTF
def pick_srtf(ready):
    return min(ready, key=lambda p: (p['left'], p['at'], p['no']))


# NPP and PP
def pick_priority(ready):
    return min(ready, key=lambda p: (p['pri'], p['at'], p['no']))


# Round Robin
def pick_rr(ready):
    return ready[0]


PICKERS = {FCFS: pick_fcfs, SJF: pick_sjf, SRTF: pick_srtf,
           NPP: pick_priority, PP: pick_priority, ROUND_ROBIN: pick_rr}


# ===== PART 5: Simulation =====
# Simulation
def add_segment(timeline, label, start, end):
    if timeline and timeline[-1][0] == label and timeline[-1][2] == start:
        timeline[-1] = (label, timeline[-1][1], end)
    else:
        timeline.append((label, start, end))


def pick(ready, algo):
    # A non-preemptive process interrupted by a higher queue must finish first
    if algo in NON_PREEMPTIVE:
        for p in ready:
            if p['left'] < p['bt']:
                return p
    return PICKERS[algo](ready)


def next_arrival(incoming, i, max_level):
    times = [p['at'] for p in incoming[i:] if p['queue'] <= max_level]
    return min(times) if times else None


def run(processes, queues):
    incoming = sorted(processes, key=lambda p: (p['at'], p['no']))
    ready = {q['level']: [] for q in queues}
    algo = {q['level']: q['algo'] for q in queues}
    quantum = {q['level']: q['quantum'] for q in queues}
    timeline = []
    clock = i = 0
    n = len(incoming)

    def admit():
        nonlocal i
        while i < n and incoming[i]['at'] <= clock:
            ready[incoming[i]['queue']].append(incoming[i])
            i += 1

    while i < n or any(ready.values()):
        admit()

        level = next((lv for lv in sorted(ready) if ready[lv]), None)
        if level is None:
            nxt = incoming[i]['at']
            add_segment(timeline, 'IDLE', clock, nxt)
            clock = nxt
            continue

        p = pick(ready[level], algo[level])

        run_time = p['left']
        limit = level if algo[level] in PREEMPTIVE else level - 1
        stop = next_arrival(incoming, i, limit) if limit >= 1 else None
        if stop is not None:
            run_time = min(run_time, stop - clock)

        used_quantum = False
        if algo[level] == ROUND_ROBIN and quantum[level] <= run_time:
            run_time = quantum[level]
            used_quantum = True

        start = clock
        clock += run_time
        p['left'] -= run_time
        add_segment(timeline, p['pid'], start, clock)
        admit()

        if p['left'] == 0:
            ready[level].remove(p)
            p['et'] = clock
            p['tt'] = p['et'] - p['at']
            p['wt'] = p['tt'] - p['bt']
        elif used_quantum:
            ready[level].remove(p)
            ready[level].append(p)


    return timeline


# ===== PART 6: Gantt chart =====
# Gantt chart
def block_width(label, start, end):
    width = end - start
    if label != 'IDLE':
        width = max(width, len(label))
    return max(width, len(str(start)))


def split_rows(timeline, max_width):
    rows, row, pos = [], [], 0
    for label, start, end in timeline:
        width = block_width(label, start, end)
        needed = pos + width + 1 + len(str(end))
        if row and needed > max_width:
            rows.append(row)
            row, pos = [], 0
        row.append((label, start, end))
        pos += width + 1
    if row:
        rows.append(row)
    return rows


def render_row(row):
    names, bar = ' ', '|'
    marks = []
    pos = 0

    for label, start, end in row:
        width = block_width(label, start, end)
        idle = label == 'IDLE'
        names += ('' if idle else label).center(width) + ' '
        bar += ('+' if idle else '-') * (end - start) + ' ' * (width - (end - start)) + '|'
        marks.append((pos, start))
        pos += width + 1
    marks.append((pos, row[-1][2]))

    axis = ''
    for col, t in marks:
        axis = axis.ljust(col) + str(t)

    return names.rstrip(), bar, axis


def print_gantt(timeline):
    print('\nGantt Chart:\n')
    for row in split_rows(timeline, CHART_WIDTH):
        for line in render_row(row):
            print(line)
        print()
    if any(label == 'IDLE' for label, _, _ in timeline):
        print()
        print()


# ===== PART 7: Outputs and main loop =====
# Outputs
def print_table(processes, show_priority):
    headers = ['P', 'AT', 'BT', 'Queue']
    keys = ['pid', 'at', 'bt', 'queue']
    if show_priority:
        headers.append('Pri')
        keys.append('pri')
    headers += ['ET', 'TT', 'WT']
    keys += ['et', 'tt', 'wt']

    rows = [['-' if p[k] is None else str(p[k]) for k in keys] for p in processes]
    widths = [max([len(h)] + [len(r[c]) for r in rows]) + 2
              for c, h in enumerate(headers)]

    print()
    print(''.join(h.ljust(w) for h, w in zip(headers, widths)))
    for r in rows:
        print(''.join(v.ljust(w) for v, w in zip(r, widths)))


def print_stats(processes, timeline):
    n = len(processes)
    total_burst = sum(p['bt'] for p in processes)
    total_time = timeline[-1][2]
    print(f'CPU Utilization              : {total_burst / total_time * 100:.2f}%')
    print(f'Average Turnaround Time (ATT): {sum(p["tt"] for p in processes) / n:.2f} ms')
    print(f'Average Waiting Time (AWT)   : {sum(p["wt"] for p in processes) / n:.2f} ms')


def clear_screen():
    print('\033[2J\033[3J\033[H', end='')


# Main function
def main():
    while True:
        clear_screen()
        print('-------------------------------------------------')
        print(f'- {ALGORITHM} SCHEDULING -')
        print('-------------------------------------------------')

        queue_count = get_queue_count()
        queues = get_queues(queue_count)
        count = get_process_count()
        get_quanta(queues)
        processes = get_processes(count, queues)

        timeline = run(processes, queues)
        show_priority = any(q['algo'] in USES_PRIORITY for q in queues)

        print_table(processes, show_priority)
        print_gantt(timeline)
        print_stats(processes, timeline)

        print()
        input('Press Enter to run again (Ctrl+C to exit)...')


if __name__ == '__main__':
    try:
        main()
    except (EOFError, KeyboardInterrupt):
        print('\nExiting.')
