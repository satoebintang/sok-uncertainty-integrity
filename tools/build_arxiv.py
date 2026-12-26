"""Package the preprint and check an independent build from the ZIP."""
from pathlib import Path
import re
import shutil
import subprocess
import tempfile
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "manuscript"
RELEASE = ROOT / "release"


def inputs():
    pending = [Path("main.tex")]
    files = {Path("main.bbl")}
    while pending:
        path = pending.pop()
        if path in files:
            continue
        files.add(path)
        for name in re.findall(r"\\input\{([^}]+)\}", (SOURCE / path).read_text()):
            pending.append(Path(name).with_suffix(".tex"))
    return sorted(files)


def metadata():
    tex = (SOURCE / "main.tex").read_text()
    title = re.search(r"\\title\{([^}]+)\}", tex)[1].replace(r"\\", " ")
    author = re.search(r"\\author\{\{\\rm ([^}]+)\}", tex)[1]
    abstract = tex.split(r"\begin{abstract}")[1].split(r"\end{abstract}")[0]
    abstract = abstract.strip().replace(r"\%", "%")
    if "\\" in abstract or len(abstract) > 1920:
        raise ValueError("Check abstract formatting or length for arXiv")
    ethics = (SOURCE / "sections/ethics_open_science.tex").read_text()
    url = re.search(r"\\url\{(https://github.com/[^}]+)\}", ethics)[1]
    return (f"Title\n{title}\n\nAuthors\n{author}\n\nSuggested primary category\ncs.CR\n\n"
            f"Comments\nCode and data: {url}\n\nAbstract\n{abstract}\n")


def main():
    RELEASE.mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory() as tmp:
        stage = Path(tmp)
        package = stage / "arxiv-source.zip"
        with ZipFile(package, "w", ZIP_DEFLATED) as archive:
            for path in inputs():
                # Fixed timestamps keep identical submission sources byte-stable.
                archive.writestr(ZipInfo(path.as_posix()), (SOURCE / path).read_bytes(),
                                 compress_type=ZIP_DEFLATED)
        with ZipFile(package) as archive:
            archive.extractall(stage)
        for _ in range(3):
            subprocess.run(["pdflatex", "-halt-on-error", "-interaction=batchmode", "main.tex"],
                           cwd=stage, check=True)
        log = (stage / "main.log").read_text(errors="replace")
        if re.search(r"undefined|multiply defined|Overfull|Rerun to get", log, re.I):
            raise ValueError("Inspect references and layout in the manuscript build")
        if (stage / "main.pdf").read_bytes() != (SOURCE / "main.pdf").read_bytes():
            raise ValueError("Extracted sources produced a different PDF")
        (RELEASE / "arxiv-metadata.txt").write_text(metadata())
        shutil.copyfile(package, RELEASE / package.name)
        shutil.copyfile(stage / "main.pdf", RELEASE / "uncertainty-integrity.pdf")
        print("Verified identical PDF from extracted arXiv sources.")


if __name__ == "__main__":
    main()
