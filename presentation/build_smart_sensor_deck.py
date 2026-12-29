"""Rebuilds the Smart Sensor case study deck on the course case study review template.

Usage: python presentation/build_smart_sensor_deck.py "<path to case study review template.pptx>"
Content is taken from ANN_Smart_Sensor_Case_Study.pptx; the diagrams are the crops in presentation/smart_sensor_assets/.
"""
import io
import sys
from pathlib import Path

from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.opc.packuri import PackURI
from pptx.util import Inches, Pt

ROOT = Path(__file__).resolve().parents[1]
ASSETS = ROOT / "presentation" / "smart_sensor_assets"
TEMPLATE = sys.argv[1] if len(sys.argv) > 1 else str(Path.home() / "Desktop/CLG/ANN/case study review template.pptx")
OUT = ROOT / "presentation" / "ANN_Smart_Sensor_Case_Study_Review.pptx"
FONT = "Times New Roman"

prs = Presentation(TEMPLATE)
LOGO = next(sh for sh in prs.slides[2].shapes if sh.shape_type == 13).image.blob
thanks = prs.slides[len(prs.slides) - 1]
thanks.part.partname = PackURI("/ppt/slides/slide99.xml")  # free slide12 for the new slides
ids = prs.slides._sldIdLst
for sld in list(ids)[1:-1]:
    prs.part.drop_rel(sld.rId)
    ids.remove(sld)


def run(p, t, size, bold=False, italic=False):
    r = p.add_run()
    r.text = t
    r.font.size, r.font.bold, r.font.italic, r.font.name = Pt(size), bold, italic, FONT
    r.font.color.rgb = RGBColor(0, 0, 0)
    return r


def textbox(slide, x, y, w, h, paras, size=15, spacing=1.3, justify=True, after=4, italic=False):
    """paras: list of str or list of (text, bold) segments."""
    tb = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_right = 0
    for i, para in enumerate(paras):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = PP_ALIGN.JUSTIFY if justify else PP_ALIGN.LEFT
        p.line_spacing = spacing
        p.space_after = Pt(after)
        for t, b in ([(para, False)] if isinstance(para, str) else para):
            run(p, t, size, b, italic)
    return tb


def new_slide(title):
    s = prs.slides.add_slide(prs.slide_layouts[1])
    for ph in list(s.placeholders):
        if ph.placeholder_format.idx != 0:
            ph._element.getparent().remove(ph._element)
    t = s.shapes.title
    t.left, t.top, t.width, t.height = Inches(0.9), Inches(1.25), Inches(9.2), Inches(0.7)
    t.text_frame.text = title
    p = t.text_frame.paragraphs[0]
    p.alignment = PP_ALIGN.CENTER
    for r in p.runs:
        r.font.size, r.font.name = Pt(26), FONT
    s.shapes.add_picture(io.BytesIO(LOGO), Inches(8.17), Inches(0.42), Inches(2.44), Inches(0.9))
    return s


def bullets(slide, y, items, size=15, x=0.7, w=9.6, spacing=1.3, h=4):
    return textbox(slide, x, y, w, h, ["• " + i if isinstance(i, str) else [("• ", False)] + i for i in items], size, spacing)


def numbered(slide, y, items, size=17):
    return textbox(slide, 0.7, y, 9.6, 5.5, [[(f"{i}. ", False), (h + " " if h else "", True), (b, False)] for i, (h, b) in enumerate(items, 1)], size, 1.25, after=8)


def picture(slide, name, x, y, w=None, h=None):
    kw = {"width": Inches(w)} if w else {"height": Inches(h)}
    return slide.shapes.add_picture(str(ASSETS / name), Inches(x), Inches(y), **kw)


def table(slide, x, y, widths, rows, size=11, row_h=0.4, bold_first_col=False):
    gt = slide.shapes.add_table(len(rows), len(widths), Inches(x), Inches(y), Inches(sum(widths)), Inches(row_h * len(rows)))
    t = gt.table
    for j, w in enumerate(widths):
        t.columns[j].width = Inches(w)
    for i, row in enumerate(rows):
        t.rows[i].height = Inches(row_h)
        for j, val in enumerate(row):
            c = t.cell(i, j)
            c.fill.solid()
            c.fill.fore_color.rgb = RGBColor(0xD9, 0xD9, 0xD9) if i == 0 else RGBColor(0xF2, 0xF2, 0xF2)
            c.margin_left = c.margin_right = Inches(0.06)
            c.margin_top = c.margin_bottom = Inches(0.03)
            c.vertical_anchor = MSO_ANCHOR.MIDDLE
            c.text_frame.word_wrap = True
            run(c.text_frame.paragraphs[0], val, size, bold=(i == 0 or (bold_first_col and j == 0)))
    return t


# 1. Title (template slide, edited in place)
s1 = prs.slides[0]
for sh in s1.shapes:
    if sh.name == "object 3":
        sh.text_frame.text = "Smart Sensor Systems with Function Approximation"
        p = sh.text_frame.paragraphs[0]
        p.alignment = PP_ALIGN.CENTER
        for r in p.runs:
            r.font.size, r.font.bold = Pt(28), True
    elif sh.name == "object 5":
        sh.left, sh.top, sh.width = Inches(0.5), Inches(5.6), Inches(3.8)
        tf = sh.text_frame
        tf.clear()
        tf.paragraphs[0].line_spacing = 1.2
        run(tf.paragraphs[0], "Guide Name:", 14, bold=True)
        for t in ("Dr. Kothai G", "Department of Computational Intelligence"):
            p = tf.add_paragraph()
            p.line_spacing = 1.2
            run(p, t, 14)
    elif sh.name == "object 6":
        sh.left, sh.top, sh.width = Inches(4.9), Inches(5.6), Inches(5.6)
        tf = sh.text_frame
        tf.clear()
        tf.paragraphs[0].line_spacing = 1.2
        run(tf.paragraphs[0], "Student Name & Registration Number", 14, bold=True)
        for n, r in (("Jai", "RA2411026010131"), ("Aggam Singh Arora", "RA2411026010139"),
                     ("Areeb Akhtar", "RA2411026010154"), ("Ujwal M", "RA2411026010157")):
            p = tf.add_paragraph()
            p.line_spacing = 1.2
            run(p, f"{n} - {r}", 14)
sub = textbox(s1, 0.9, 3.7, 9.2, 0.9, ["Case Study Review: 21CSE326T Artificial Neural Networks  |  LLT-1 Case Study 1",
                                       "SRM Institute of Science and Technology, Kattankulathur"], size=14, justify=False)
for p in sub.text_frame.paragraphs:
    p.alignment = PP_ALIGN.CENTER

# 2. Introduction
s = new_slide("Introduction")
bullets(s, 2.1, ["A smart sensor adds conditioning, processing and analysis to a basic sensor. The ANN sits in the intelligent analysis stage.",
                 "Raw signals are noisy, nonlinear and affected by the environment, so processing is needed to turn them into reliable values."], size=15, h=1.6)
picture(s, "flow.png", 0.7, 3.65, w=9.6)
table(s, 0.7, 5.5, [1.6, 3.4, 4.6], [
    ["Aspect", "Conventional sensor", "Smart sensor"],
    ["Output", "Raw analog signal", "Digitised, processed value"],
    ["Correction", "Fixed calibration, applied manually", "On-board compensation, can use a learned model"],
    ["Inputs used", "One measured variable", "Several channels combined"],
    ["Processing", "Done outside the sensor", "Built into the sensing unit"],
], size=11, row_h=0.36, bold_first_col=True)
textbox(s, 0.7, 7.4, 9.6, 0.5, ["Common sensor types: temperature (thermistor, RTD), pressure (piezoresistive, capacitive), vibration (accelerometer), humidity (capacitive, resistive), optical (photodiode, LDR)."], size=11, spacing=1.1, justify=False)

# 3. Abstract
s = new_slide("Abstract")
bullets(s, 2.15, [
    "Smart sensors combine sensing with on-board processing, but raw sensor signals are noisy, nonlinear and affected by the environment.",
    "This case study treats a sensor as an unknown function and uses an ANN to learn the mapping ŷ = f(x; θ) from several sensor inputs to a desired output, which is function approximation.",
    "It covers the ANN-based smart sensor framework, the network architecture, and training by forward propagation, MSE loss, backpropagation and gradient descent.",
    "A simulated toy example (40 noisy samples, a 1-8-1 tanh network) gives a mean squared error of 0.003 for the ANN against 0.706 for a linear fit.",
    "The industry applications shown are illustrative. Any gain depends on representative training data and validation on unseen readings.",
], size=17, spacing=1.4)

# 4. Problem statement
s = new_slide("Problem Statement")
table(s, 0.7, 2.15, [2.8, 6.8], [
    ["Limitation", "Effect on the measurement"],
    ["Measurement noise", "Random fluctuations hide small changes"],
    ["Sensor drift", "Characteristics shift slowly with ageing and use"],
    ["Nonlinear response", "Output is not proportional to input over the full range"],
    ["Environmental interference", "Temperature, humidity or EMI alter the reading"],
    ["Calibration errors", "Few calibration points; curve-fit residuals remain"],
    ["Coupled variables", "Output depends on several sensors jointly"],
], size=12, row_h=0.4, bold_first_col=True)
bullets(s, 5.2, [
    [("Traditional calibration: ", True), ("fits a fixed formula (polynomial or look-up table), usually for one input under fixed conditions. It handles a single curve but not interacting variables.", False)],
    [("Central problem: ", True), ("how can a system learn the relationship between several sensor inputs and a desired output without relying entirely on manually defined models?", False)],
    [("Proposed direction: ", True), ("treat the sensor as an unknown function and let an ANN learn the mapping from data. Any gain depends on good training data and validation on unseen readings.", False)],
], size=14, spacing=1.25)

# 5. Literature survey
s = new_slide("Literature Survey")
table(s, 0.6, 2.2, [0.5, 2.7, 2.0, 2.1, 2.1], [
    ["S.No.", "Title / Author / Publication", "Objective", "Methodology", "Result / Contribution"],
    ["1", "Multilayer feedforward networks are universal approximators. K. Hornik, M. Stinchcombe, H. White. Neural Networks 2(5), 1989. ",
     "Show whether feedforward networks can approximate arbitrary mappings", "Mathematical proof using the Stone-Weierstrass theorem",
     "One hidden layer with enough units approximates continuous functions to any accuracy (existence result)"],
    ["2", "An intelligent pressure sensor with self-calibration capability using artificial neural networks. S. K. Rath, J. C. Patra, A. C. Kot. IEEE Int. Conf. SMC, 2000.",
     "Self-calibrate a capacitive pressure sensor against nonlinearity and temperature", "ANN model of the sensor characteristic; simulation over -50 to 150 °C; microcontroller scheme",
     "ANN gives automatic nonlinear compensation and calibration of the pressure readout"],
    ["3", "Development of Laguerre neural-network-based intelligent sensors for wireless sensor networks. J. C. Patra, P. K. Meher, G. Chakraborty. IEEE Trans. Instrum. Meas. 60(3), 2011.",
     "Compensate nonlinearity and environmental effects in smart sensors at low computing cost", "Laguerre neural network used for linearisation and auto-compensation",
     "Performance similar to an MLP with much lower computational resources"],
    ["4", "Machine learning-enabled smart sensor systems. N. Ha, K. Xu, G. Ren, A. Mitchell, J. Z. Ou. Adv. Intell. Syst. 2(9), 2020.",
     "Review how machine learning is used in smart sensor systems", "Literature review of physical, chemical and visual sensing applications",
     "Trend towards replacing non-neural models with neural-network models"],
], size=10, row_h=1.15)
textbox(s, 0.6, 7.85, 9.4, 0.4, ["Details checked against publisher and index records. Findings are paraphrased from abstracts; see each paper for numerical results."], size=10, spacing=1.0, justify=False, italic=True)

# 6. Research gaps
s = new_slide("Research Gaps")
numbered(s, 2.15, [
    ("Single-curve calibration:", "traditional calibration fits a fixed formula, usually for one input under fixed conditions, and does not handle interacting variables."),
    ("Dependence on data:", "an ANN needs good-quality, representative training data and degrades when conditions differ from the training data."),
    ("Existence is not training:", "the universal approximation result shows that a good approximation exists, not that training will find it (Hornik et al., 1989)."),
    ("Interpretability and cost:", "networks are hard to interpret and need computation on the sensor; Laguerre networks were proposed for lower cost (Patra et al., 2011)."),
    ("Validation:", "the industry applications shown are illustrative and were not experimentally validated in this study."),
], size=16)

# 7. Objectives
s = new_slide("Objectives")
numbered(s, 2.15, [
    ("", "To explain how a smart sensor system works and where an ANN fits in it."),
    ("", "To formulate sensor calibration and estimation as function approximation, ŷ = f(x; θ)."),
    ("", "To describe the ANN-based smart sensor framework and the network architecture."),
    ("", "To describe training and prediction: forward propagation, MSE loss, backpropagation, gradient descent and data splits."),
    ("", "To illustrate the idea on a simulated nonlinear example and compare it with a linear fit."),
    ("", "To summarise applications across industries and published sensor-specific work, with advantages, challenges and future scope."),
], size=16)

# 8. Function approximation
s = new_slide("Function Approximation")
bullets(s, 2.1, [
    "Learn a model that reproduces an unknown input-output relationship from measured samples.",
    [("y = f(x₁, x₂, x₃, …, xₙ)        ŷ = f(x; θ)", True)],
    "x: sensor inputs;  θ: trainable weights and biases;  ŷ: predicted output.",
    [("Why not a straight line? ", True), ("Sensor responses are often curved (thermistor, capacitive pressure) and shift with temperature. A linear fit is only good over a narrow range; an ANN can follow the curve.", False)],
], size=14, spacing=1.25)
picture(s, "chart.png", 0.7, 4.2, w=5.2)
textbox(s, 6.2, 4.5, 4.1, 3, ["Simulated toy example: f(x) = 0.5x + 1.2 sin(1.4x). A 1-8-1 tanh network was trained on 40 noisy samples.",
                              "Mean squared error against the true curve: linear fit 0.706, ANN 0.003.",
                              "The straight line misses the oscillation; the ANN follows it."], size=13, spacing=1.25)

# 9. Role of ANN
s = new_slide("Role of ANN in Smart Sensor Systems")
bullets(s, 2.1, [
    [("Nonlinear relationships: ", True), ("hidden layers learn curved input-output maps.", False)],
    [("Multiple inputs: ", True), ("several sensor channels feed one model.", False)],
    [("Pattern identification: ", True), ("picks up structure in readings.", False)],
    [("Error correction: ", True), ("compensates drift and cross-sensitivity.", False)],
    [("Prediction: ", True), ("estimates values that are not measured directly.", False)],
    [("Adaptation: ", True), ("can be retrained as the data changes.", False)],
], size=14, x=0.7, w=4.6, spacing=1.2)
textbox(s, 0.7, 6.1, 4.6, 2, [[("Biological inspiration. ", True), ("Dendrites receive signals, synapse strength sets how much each counts, the cell body sums them and the axon passes the result on. An artificial neuron keeps only this idea in mathematical form.", False)]], size=13, spacing=1.2)
picture(s, "neuron.png", 5.6, 2.2, w=4.7)

# 10. Framework
s = new_slide("ANN-Based Smart Sensor Framework")
picture(s, "framework.png", 0.7, 2.1, w=9.6)
textbox(s, 0.7, 5.0, 9.6, 1, [[("Application independence. ", True), ("Only the number of inputs n and the meaning of ŷ change from one system to another. The blocks, the training procedure and the network structure stay the same.", False)]], size=14, spacing=1.25)
table(s, 0.7, 6.1, [2.2, 3.7, 3.7], [
    ["", "Traditional", "ANN-based"],
    ["Model", "Chosen formula", "Learned mapping"],
    ["Inputs", "Usually one", "Many together"],
    ["Parameters", "Few, fitted to points", "θ learned from data"],
], size=12, row_h=0.42, bold_first_col=True)

# 11. Architecture
s = new_slide("Neural Network Architecture")
picture(s, "network.png", 0.7, 2.1, w=5.4)
textbox(s, 6.4, 2.2, 3.9, 1.6, [[("z = Σ wᵢxᵢ + b,   a = φ(z)", True)], "wᵢ weights, xᵢ inputs, b bias, φ activation, a neuron output. Each neuron uses a weighted sum, a bias and an activation φ."], size=13, spacing=1.2, justify=False)
table(s, 6.4, 3.8, [0.9, 1.1, 1.9], [
    ["φ", "Range", "Relevance"],
    ["ReLU", "[0, ∞)", "Cheap; common in hidden layers"],
    ["Sigmoid", "(0, 1)", "Smooth; saturates at the ends"],
    ["tanh", "(−1, 1)", "Zero-centred; smooth fits"],
], size=10.5, row_h=0.5, bold_first_col=True)
bullets(s, 5.9, [
    [("Input: ", True), ("one node per (normalised) sensor reading.", False)],
    [("Hidden: ", True), ("weighted sums and nonlinear φ build intermediate features.", False)],
    [("Output: ", True), ("a linear node gives the estimate ŷ for regression.", False)],
], size=14, spacing=1.25)
textbox(s, 0.7, 7.5, 9.6, 0.8, ["A network with one hidden layer and enough hidden units can approximate any continuous function on a compact set (Hornik et al., 1989). This says an approximation exists, not that training will find it."], size=12, spacing=1.15, italic=True)

# 12. Methodology
s = new_slide("Working Methodology: Training and Prediction")
picture(s, "method.png", 0.7, 2.1, w=9.6)
cols = [("Loss and update", ["MSE = (1/N) Σ (yᵢ − ŷᵢ)²", "Gradient descent moves θ against the gradient: θ ← θ − η ∂MSE/∂θ"]),
        ("Data splits", ["Training: weights are updated on it", "Validation: tunes size, η and stopping", "Test: used once for the final estimate"]),
        ("Forward vs backward", ["Forward: inputs to ŷ, no learning", "Backward: error sent back by the chain rule to get gradients"])]
for k, (head, items) in enumerate(cols):
    textbox(s, 0.7 + k * 3.25, 5.1, 3.05, 3, [[(head, True)]] + items, size=12.5, spacing=1.2, justify=False, after=6)

# 13. Applications
s = new_slide("Applications Across Industries")
picture(s, "apps.png", 0.7, 2.1, w=9.6)
textbox(s, 0.7, 6.1, 9.6, 1.2, ["These are illustrative use cases of the same mapping ŷ = f(x; θ), not experimentally validated results of this study. Validated sensor-specific work is summarised in the literature survey."], size=13, spacing=1.25, italic=True)

# 14. Advantages, challenges, future scope
s = new_slide("Advantages, Challenges and Future Scope")
cols = [("Advantages", ["Models nonlinear behaviour", "Processes multiple inputs together", "Better estimates when well trained", "Learns complex relationships", "Less dependence on hand-built models"]),
        ("Challenges", ["Needs good-quality training data", "Computational requirements", "Overfitting", "Limited interpretability", "Degrades when conditions differ from training data"]),
        ("Future scope", ["Edge AI smart sensors", "Self-calibrating sensor systems", "IoT integration", "Real-time intelligent monitoring", "More energy-efficient networks"])]
for k, (head, items) in enumerate(cols):
    x = 0.7 + k * 3.25
    table(s, x, 2.15, [3.05], [[head]], size=14, row_h=0.45)
    textbox(s, x, 2.8, 3.05, 4, ["• " + i for i in items], size=13.5, spacing=1.3, justify=False, after=8)
textbox(s, 0.7, 6.9, 9.6, 0.7, ["These benefits hold only when the network is trained on representative data and checked on a held-out test set."], size=13, italic=True)

# 15. Conclusion
s = new_slide("Conclusion")
bullets(s, 2.15, [
    "Smart sensors combine sensing with intelligent data processing.",
    "Function approximation lets an ANN learn input-output relationships.",
    "Multilayer networks can model nonlinear sensor behaviour.",
    "Training uses forward propagation, loss calculation and backpropagation.",
    "The same approach applies across industries.",
], size=17, spacing=1.4)
textbox(s, 0.7, 5.6, 9.6, 2, ["ANN-based function approximation lets a smart sensor learn its own input-output behaviour from data, handling nonlinearity and cross-sensitivity that fixed formulas miss, provided it is trained on representative data and verified on unseen readings."], size=15, spacing=1.35)

# 16. References
s = new_slide("References")
REFS = [
    "K. Hornik, M. Stinchcombe and H. White, “Multilayer feedforward networks are universal approximators,” Neural Networks, vol. 2, no. 5, pp. 359-366, 1989. doi:10.1016/0893-6080(89)90020-8",
    "S. K. Rath, J. C. Patra and A. C. Kot, “An intelligent pressure sensor with self-calibration capability using artificial neural networks,” in Proc. IEEE Int. Conf. Syst., Man, Cybern., Nashville, TN, 2000. doi:10.1109/ICSMC.2000.884379",
    "J. C. Patra, P. K. Meher and G. Chakraborty, “Development of Laguerre neural-network-based intelligent sensors for wireless sensor networks,” IEEE Trans. Instrum. Meas., vol. 60, no. 3, 2011. doi:10.1109/TIM.2010.2082390",
    "N. Ha, K. Xu, G. Ren, A. Mitchell and J. Z. Ou, “Machine learning-enabled smart sensor systems,” Adv. Intell. Syst., vol. 2, no. 9, 2020. doi:10.1002/aisy.202000063",
]
textbox(s, 0.7, 2.2, 9.6, 5, [[(f"{i}. ", False), (r, False)] for i, r in enumerate(REFS, 1)], size=14, spacing=1.3, after=10)

# Thank You slide goes last
ids = prs.slides._sldIdLst
ty = next(e for e in ids if prs.part.related_part(e.rId).slide is thanks)
ids.remove(ty)
ids.append(ty)

prs.save(OUT)
print("saved", OUT, len(prs.slides), "slides")
