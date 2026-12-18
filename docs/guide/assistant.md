# Assistant

Ask about your data in plain language. The Assistant runs the Studio's own tools and reports what they measure.
The model runs on your computer, so your data stays there.

## Set it up

1. Install [Ollama](https://ollama.com/download) and start it.
2. Download the default model (about 18 GB on disk, so use a computer with plenty of memory):

    ```bash
    ollama pull qwen3.8:27b
    ```

3. Open NUScope Studio, in a browser or as the [desktop app](desktop-app.md), and choose **Assistant** in the header.

If Ollama is not running or the model is missing, the panel says so and shows the command that fixes it.

## Ask

- *What is the lattice period?*
- *Count the particles and give the mean diameter.*
- *Is this file still signed?*
- *Open the newest file in the folder and describe it.*

"This file" is the dataset on screen. Each tool call is listed as it runs, and its result appears in the Studio as if
you had clicked the tool yourself: a new dataset, a table and chart under **Analyze**, or the seal under **History**.
The buttons below an answer open the dataset or table its numbers come from. **Stop** ends a reply; an analysis
that has already started finishes first.

## What it can do

| Runs directly | Asks you first | Cannot do |
|---|---|---|
| List and search the data folder, open files | Save a file, signed or not | Run code or commands |
| Read calibration, metadata and history; check a seal | Change the pixel size | Reach files outside the data folder |
| Statistics, denoise, background, Fourier transform, radial and line profiles, particles, threshold, crop, bin | Build an RO-Crate package | Create signing keys, close data, use Globus or web addresses |

Analysis results stay in memory until you save them. For the steps in the middle column, a card shows exactly what
will happen: the file name, whether an existing file is replaced, and whose key signs it. Nothing runs until you
agree. The program enforces this, not the model, so text hidden in a file name or in metadata cannot get
around it.

## Can I trust the numbers?

- Peaks, periods, counts and averages are worked out by NUScope. The model only repeats them.
- A number in an answer that matches no tool result is underlined and listed under the answer. This check compares
  values. It cannot tell whether the model attached a right number to the wrong quantity, or chose a poor
  threshold, so look at the result it links to.
- The model reads numbers and metadata. It does not see the image.

## What is recorded

A step requested through the Assistant names it, the model and the model's digest among the agents of that step, inside
the hash chain that the file's seal covers. The History tab shows *Requested through the Assistant* with the model name,
and the PROV-JSON export includes it.

For measurements that give a table or values (particles, profiles, statistics), this is shown on the result card only: the
Studio does not add measurements to a dataset's history or to the CSV file. The conversation itself is kept in memory and
is gone when you reload the page.

## Choose a model

The menu lists the installed models that can call tools. Larger models choose tools more reliably.

**Cloud models** (Ollama names that end in `cloud`) run on Ollama's servers: your questions, file names, metadata and
measurements leave your computer. They are hidden until you tick **Show cloud models**, are labelled in the menu, and the
setting is off again after a reload. The panel also warns you when `OLLAMA_HOST` points to another computer.

| Setting | Default | |
|---|---|---|
| `OLLAMA_HOST` | `http://127.0.0.1:11434` | Where Ollama runs |
| `NUSCOPE_ASSISTANT_MODEL` | `qwen3.8:27b` | The model chosen at first |
