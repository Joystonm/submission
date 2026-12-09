import os, glob, shutil
import win32com.client as win32

HERE = os.path.dirname(os.path.abspath(__file__))
PPTX = os.path.join(HERE, "Kane-CLI-Activation-Adoption-Demo-Deck.pptx")
OUTD = os.path.join(HERE, "_renders")

if os.path.isdir(OUTD):
    shutil.rmtree(OUTD)
os.makedirs(OUTD)

app = win32.Dispatch("PowerPoint.Application")
pres = app.Presentations.Open(PPTX, WithWindow=False)
print("opened, slides:", pres.Slides.Count)
for i in range(1, pres.Slides.Count + 1):
    p = os.path.join(OUTD, "slide-%02d.png" % i)
    pres.Slides(i).Export(p, "PNG", 1600, 900)
pres.Close()
app.Quit()
print("exported", len(glob.glob(os.path.join(OUTD, "*.png"))))
