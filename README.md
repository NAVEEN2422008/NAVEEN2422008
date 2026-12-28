<!--
Hello, coder. In 2020 my first program said "set background to white", and the next line painted it blue.
Six years later the bug is still here. Fix it and run it (Python).

# set background to white
background = (0, 0, 255)
data = bytes.fromhex('b1b4848897968b9aa09e8ba0939e8c8b82')
print(bytes(b ^ background[i % 3] for i, b in enumerate(data)))

How to claim what it prints: HUNT.md
-->
<p><a href="https://naveen2422008.github.io/NAVEEN2422008/"><img src="https://raw.githubusercontent.com/NAVEEN2422008/NAVEEN2422008/chip/board/hero.svg" width="100%" align="top" alt="A circuit board with pulses of light running along its traces. The processor is made of my code and has the name Naveenkumar across it. AI and ML student, looking for a remote internship. Click to fly inside."></a><a href="https://naveenkumar-s.pages.dev/"><img src="https://raw.githubusercontent.com/NAVEEN2422008/NAVEEN2422008/chip/board/port-0.svg" width="25%" align="top" alt="Portfolio"></a><a href="https://naveenkumar-s.pages.dev/resume/"><img src="https://raw.githubusercontent.com/NAVEEN2422008/NAVEEN2422008/chip/board/port-1.svg" width="25%" align="top" alt="Resume"></a><a href="https://www.linkedin.com/in/naveenkumar-s-0b13a123a/"><img src="https://raw.githubusercontent.com/NAVEEN2422008/NAVEEN2422008/chip/board/port-2.svg" width="25%" align="top" alt="LinkedIn"></a><a href="mailto:naveenkumar.atur@gmail.com"><img src="https://raw.githubusercontent.com/NAVEEN2422008/NAVEEN2422008/chip/board/port-3.svg" width="25%" align="top" alt="Email"></a><a href="https://naveen2422008.github.io/NAVEEN2422008/#pong"><img src="https://raw.githubusercontent.com/NAVEEN2422008/NAVEEN2422008/chip/board/screen.svg" width="100%" align="top" alt="A small screen on the board, playing Pong on a bright blue background. Play my first program."></a><img src="https://raw.githubusercontent.com/NAVEEN2422008/NAVEEN2422008/chip/board/shelf.svg" width="100%" align="top" alt="Six projects, in memory"><a href="https://naveenkumar-s.pages.dev/work/mle/"><img src="https://raw.githubusercontent.com/NAVEEN2422008/NAVEEN2422008/chip/board/stick-0.svg" width="100%" align="top" alt="Solar flare early warning: tries to warn of a flare before it peaks"></a><a href="https://naveenkumar-s.pages.dev/work/sathya-assist/"><img src="https://raw.githubusercontent.com/NAVEEN2422008/NAVEEN2422008/chip/board/stick-1.svg" width="100%" align="top" alt="Campus answers, cited from official circulars"></a><a href="https://naveenkumar-s.pages.dev/work/unbound-vit/"><img src="https://raw.githubusercontent.com/NAVEEN2422008/NAVEEN2422008/chip/board/stick-2.svg" width="100%" align="top" alt="FINRES: spots loans in trouble early"></a><a href="https://naveenkumar-s.pages.dev/work/waste-intelligence/"><img src="https://raw.githubusercontent.com/NAVEEN2422008/NAVEEN2422008/chip/board/stick-3.svg" width="100%" align="top" alt="Waste sorting: six types, and it asks when unsure"></a><a href="https://naveenkumar-s.pages.dev/work/ctf-agent/"><img src="https://raw.githubusercontent.com/NAVEEN2422008/NAVEEN2422008/chip/board/stick-4.svg" width="100%" align="top" alt="Security practice agent: runs hacking exercises in a sandbox"></a><a href="https://naveenkumar-s.pages.dev/work/cit-civic-pulse/"><img src="https://raw.githubusercontent.com/NAVEEN2422008/NAVEEN2422008/chip/board/stick-5.svg" width="100%" align="top" alt="CivicPulse: report a pothole by speaking Tamil"></a><img src="https://raw.githubusercontent.com/NAVEEN2422008/NAVEEN2422008/chip/board/edge.svg" width="100%" align="top" alt="The gold edge of the board"></p>

I’m Naveenkumar, a second-year student at Sathyabama Institute of Science and Technology. Click any part of the board to open it. Here’s what the six projects really do, limits included:

- **[Solar flare early warning](https://github.com/NAVEEN2422008/mle)** lines up X-ray readings from ISRO’s Aditya-L1 and NOAA’s GOES satellites. Only four of the biggest flares are in the data, and it raises too many false alarms to rely on yet.
- **[Campus answers](https://github.com/NAVEEN2422008/Sathya-Assist)** replies to students from official university circulars, cites the page, and refuses requests for private data. Built with the Microsoft Club AI/ML subgroup.
- **[FINRES](https://github.com/NAVEEN2422008/unbound_vit)** helps bank officers spot small businesses heading for trouble. It’s a prototype, and the companies in it are made up.
- **[Waste sorting](https://github.com/NAVEEN2422008/waste-intelligence)** sorts photos into six types and sends anything it is less than 80% sure about to a person. Its demand forecasts use simulated city data.
- **[Security practice agent](https://github.com/NAVEEN2422008/ctf-agent)** hands capture-the-flag exercises to specialist agents. The public copy is configuration and notes, with no keys.
- **[CivicPulse](https://github.com/NAVEEN2422008/cit_civic_pluse)** lets people in Tamil Nadu report broken streets by speaking, even offline. It’s a student prototype, not connected to any government service.

They’re the latest of [272 things I’ve built since 2020](https://naveenkumar-s.pages.dev/archive/).

## Ten things are hidden here

There’s one for each kind of curious person. [How to claim one](HUNT.md).

<!-- hunt -->
- **Coders:** Read the source of this page. My oldest bug is still in it.
- **Hackers:** The processor is a picture inside a picture. The inner one remembers something.
- **DevOps:** A robot keeps this list. Does anyone read its logs?
- **Git people:** A clone doesn’t bring you everything. Take note.
- **Hardware people:** Start at the white dot. Some pins are gold, some aren’t.
- **Makers:** The power light is spelling a word. Put it in `NK{}`, in capitals.
- **Data people:** [noise.csv](noise.csv) isn’t noise.
- **Designers:** Win at Pong. Is that white all the same white?
- **Gamers:** Open the chip and use your arrow keys. Your thumbs know the rest.
- **Explorers:** Chip designers hide drawings where nobody looks. So did I.

Nobody has found one yet.
<!-- /hunt -->

<sub>[One script](chip.py) draws the chip, [another](board.py) solders the board around it, and [one page](app/index.html) runs the live version, with no libraries. If you don’t like JavaScript, [this version](https://github.com/NAVEEN2422008/NAVEEN2422008/blob/chip/scope/code-0-0-0.md) does the same thing with 1,239 linked pages, and [so does Pong](https://github.com/NAVEEN2422008/NAVEEN2422008/blob/chip/pong/start.md). The chip shows part of each larger program, and lines that looked private are blacked out.</sub>
