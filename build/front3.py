"""Cover letter, contribution-to-the-field statement and submission guide for the Frontiers in Education submission."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from docxlib import *
from v3 import *
import ms3, re
OUTD = str(ROOT) + '/submission'
HR = ms3.HR; ca = ms3.ca
body_words = sum(len(re.sub(r'[*^~]', '', t).split()) for k, t in ms3.BODY if k == 'p')

# ------------------------------------------------------------------ contribution to the field (max 200 words)
CTF = ("Students are expected to use generative artificial intelligence with the possibility of error in view, because tools such as ChatGPT produce fluent text that is sometimes "
       "wrong. Surveys report how many students rate these tools favourably and how many are concerned about them as separate figures, so it is not known how the two judgements "
       "combine within the same students. In two international surveys of more than 27,000 student users of ChatGPT in 123 countries, we show that among students who rated "
       f"ChatGPT’s information as reliable and accurate, about {HR['1']['agree']['pct']:.0f}% shared the concern that it might mislead with inaccurate information and about "
       f"{HR['1']['disagree']['pct']:.0f}% rejected it. We qualify this finding: it partly reflects a generally lower level of concern, varies with response style, language and "
       "country, is unrelated to intensity of use once reliability ratings are held constant, and is accompanied by more concern among students who report an institutional policy, though not only about accuracy. We also show how "
       "composite scores that contain near-opposite items yield associations that mainly restate item content. The contribution is a transparent, qualified description of a "
       "combination of judgements that AI literacy guidance and studies of verification behaviour need to address.")
assert len(CTF.split()) <= 200, len(CTF.split())
D = new_doc(double=False)
para(D, '**Contribution to the field statement** (for the submission form; maximum 200 words)', indent=False, space_after=8)
para(D, CTF, indent=False, space_after=8); para(D, f'Word count: {len(CTF.split())}', indent=False)
D.save(f'{OUTD}/Contribution_to_the_Field.docx')

# ------------------------------------------------------------------ cover letter
D = new_doc(double=False)
for t in ['Dr Xin Zhao (Skye), corresponding author', 'Manchester Institute of Education, School of Environment, Education and Development', 'The University of Manchester, Manchester, United Kingdom', 'skye.zhao@manchester.ac.uk', '', '[Date]', '',
          'The Specialty Chief Editor', '*Frontiers in Education*', '']:
    para(D, t, indent=False)
para(D, 'Dear Editor,', indent=False, space_after=8)
letter = [
 f"We submit the manuscript “{ms3.TITLE}” for consideration as an Original Research article in *Frontiers in Education*.",
 f"The manuscript asks how two judgements are combined within the same students: the rating of ChatGPT’s information as reliable and accurate, and the concern that ChatGPT might "
 f"mislead with inaccurate information. Surveys usually report the two as separate percentages. We analysed two openly available international surveys of university students, "
 f"conducted a year apart with the same questionnaire (2023–2024 and 2024–2025; {comma(R['n']['all'])} ChatGPT users in 123 countries). Among students who agreed both that ChatGPT can "
 f"provide reliable information and that they were satisfied with the accuracy of its information, {n1(HR['1']['agree']['pct'])}% in the first survey and "
 f"{n1(HR['2']['agree']['pct'])}% in the second shared the concern, and {n1(HR['1']['disagree']['pct'])}% and {n1(HR['2']['disagree']['pct'])}% rejected it. The manuscript reports "
 f"this result together with the analyses that qualify it: the association is moderate; it is partly an expression of a generally lower level of concern and of response style; "
 f"its direction is the same in all {CO2['n']} countries with sufficient data but its size varies between countries and language versions; more intensive users were not more "
 f"concerned; and the association with a reported institutional policy is largely one with students’ own knowledge of a policy and is only partly specific to accuracy.",
 "We would like to be explicit about the status of the analyses. The study followed an analysis plan, a latent profile analysis, that we deposited on the Open Science Framework on 5 May 2026; it was not submitted as a time-stamped registration. When the registered specification was estimated "
 "correctly, it met its own selection criteria at no number of profiles, and the revised typology proved sensitive to specification. An earlier manuscript from this project, "
 "built on the profile analysis, was rejected by another journal after review. That review and our own re-examination of the items led to the present, different analysis, which "
 "works directly with the items concerned, was specified after the data had been examined and is labelled as exploratory throughout. The analyses added after the first results had been "
 "examined, including those that weaken our initial reading, are reported. The registered analysis is reported in full, with a table "
 "of all deviations, in Supplementary Material 2. The code, the dated analysis plans, the earlier versions of the analysis and all result files are public.",
 "We believe the manuscript suits the journal’s emphasis on sound and transparent research. Its conclusions are limited to what the data support: it describes stated judgements "
 "in large convenience samples, makes no causal claims and does not claim to measure behaviour.",
 "The manuscript is original, has not been published and is not under consideration elsewhere. All authors have approved the submission and declare no competing interests.",
 "Thank you for considering our submission.",
]
for t in letter: para(D, t, indent=False, space_after=8)
for t in ['Yours sincerely,', '', 'Xin Zhao (Skye), on behalf of all authors']: para(D, t, indent=False)
D.save(f'{OUTD}/Cover_Letter.docx')

# ------------------------------------------------------------------ submission guide for the authors
D = new_doc(double=False)
para(D, '**Submission guide for the authors: Frontiers in Education**', indent=False, size=14, space_after=8)
para(D, 'This file is for you, not for the journal.', indent=False, space_after=8)
def sec(t): heading(D, t, 2)
def bl(items):
    for it in items: para(D, '• ' + it, indent=False, space_after=3)
sec('1. What this version is, and why it differs from the earlier ones')
bl(["The paper is no longer built on the profile analysis or on a regression of “awareness” on “trust”. The registered trust and capability composites contain three items (“can provide "
    "reliable information”, “satisfied with the quality of information”, “satisfied with the accuracy of the information”) that are close to the opposite of the outcome item (“might "
    "mislead with inaccurate information”). A reviewer who reads the item table would see that such an association mostly restates the items.",
    "The analysis now asks the question directly: among students who rate ChatGPT’s information as reliable and accurate, how many share and how many reject the concern that it might "
    f"mislead? The answer (about {HR['1']['agree']['pct']:.0f}% share it, about {HR['1']['disagree']['pct']:.0f}% reject it) is almost identical in the two surveys.",
    "After the first results had been examined, several claims of the first draft were found to go beyond the data, and the manuscript was rewritten accordingly. The main changes: (a) the terms “trusting students”, “cautious trust” and “unguarded trust” were "
    "replaced by literal descriptions, because the outcome is a concern item and not a measure of caution or calibration; (b) the claim that the lower concern is specific to accuracy "
    "was corrected: students with high reliability ratings also reject the other concerns more often, by about a third as much; (c) the claim that use is unrelated to the concern was "
    "replaced by the fuller picture (slightly negative overall, zero once reliability ratings are held constant, positive in one group and negative in another); (d) the policy finding "
    "is now presented as an association with the student’s own report, with the within-institution analysis and the partial lack of specificity; (e) results by language version, "
    "country heterogeneity, response styles and a data-quality screen were added; (f) inference uses cluster-robust standard errors and Holm adjustment; (g) the claim about the "
    "Human Development Index and all prescriptive implications were removed; (h) the word “global” was replaced by “international”.",
    "The pre-registered latent profile analysis is kept as a secondary analysis (Section 3.9) and reported in full in Supplementary Material 2, unchanged in substance."])
sec('2. Files')
bl(["Manuscript.docx: title page, abstract, main text, statements, references, six tables and three figure captions. Upload as the manuscript file.",
    "Figure1, Figure2, Figure3 (.tiff, 300 dpi, RGB, 180 mm wide): upload separately as figures, in order. PNG copies are included for your own use.",
    "Supplementary_Material_1.docx: Tables S1 to S17 and Figures S1 and S2 for the analyses of the article. Supplementary_Material_2.docx: the registered analysis (Tables S18 to S40, "
    "Figures S3 to S5). Upload both as Supplementary Material.",
    "Contribution_to_the_Field.docx: paste the paragraph into the submission form.",
    "Cover_Letter.docx: optional at Frontiers; paste or upload if you wish. Add the date.",
    "learning-agency-2026-v3.zip: code, plans and result files for the public repository.",
    "OSF_update_note_v3.txt: text to add to the OSF registration."])
sec('3. Before you submit')
bl(["**Author contributions.** The CRediT roles for Tahereh Movahhedi, Xin Zhao, S. Amin Salamatian and Mohammad Sajjad Zareian are proposed entries based on the work as it was divided; each author must confirm or correct their own roles. Every author must "
    "meet the authorship criteria, approve the submitted version and have a Frontiers (Loop) account.",
    "**Corresponding author.** The manuscript and the cover letter name Xin Zhao (Skye) with skye.zhao@manchester.ac.uk (from your records). Check the address with her; it must be the one in her Frontiers (Loop) account.",
    "**Names and affiliations.** “Xin Zhao (Skye)” is printed as you supplied it; use the form under which she publishes. The Manchester affiliation was shortened by removing the building and "
    "street address. Your affiliation is given as “Department of Computing, University of Staffordshire”, as you supplied it; earlier files used “School of Digital, Technology, Innovation "
    "and Business”. Check which is correct. Add ORCID identifiers in the submission system.",
    "**Other journals.** The manuscript must not be under consideration elsewhere. If any earlier version is still with another journal, withdraw it first. The cover letter says that an "
    "earlier manuscript from this project was rejected by another journal after review; adjust the sentence if that is not an accurate description.",
    "**Repository.** The Data availability statement points to https://github.com/salisadegh/learning-agency-2026 and says that the earlier versions of the analysis are there. Add the content of "
    "learning-agency-2026-v3.zip to the repository without deleting the history of the earlier versions, and tag a release (v3.0) before you submit, so that reviewers find the code that "
    "produced this manuscript.",
    "**OSF.** Add the text in OSF_update_note_v3.txt as an update to the registration.",
    "**Section 2.4 of the manuscript** states that two earlier versions of the analysis treated the profile analysis as primary and that the first used a wrong convergence tolerance. This "
    "disclosure is deliberate: the public OSF and GitHub history show it, and a reviewer who finds it undisclosed will not trust the rest.",
    "**References to check once.** (1) Ravšelj et al. (2025a, PLOS ONE): a correction notice was reportedly published in 2026; check that it does not affect how the article is cited. "
    "(2) The statements about Amoozadeh et al. (2024), Chan and Hu (2023) and Wang et al. (2025) are worded cautiously from the abstracts; confirm them against the full texts. "
    "(3) Freeman (2024: 35% did not know how often generative AI produces made-up facts) and Freeman (2025: 51% named false results or hallucinations as something that puts them off) and "
    "Krupp et al. (2024: nearly half of solutions wrongly assumed correct) were checked against the sources in December 2026. (4) A reference to Song et al. (2026) that appeared in earlier "
    "versions could not be found in any index and has been removed from the article and the supplement. (5) The Human Development Index values used in the registered analysis come from the "
    "Gapminder repository, which distributes the UNDP series; the supplement now cites the 2025 Human Development Report. Confirm the release if you can.",
    "**Fee.** The article processing charge for an Original Research article in Frontiers in Education was listed as CHF 2,195 when this guide was written. Check the current amount and whether "
    "one of the authors’ institutions has an agreement with Frontiers that covers it.",
    "**Research assessment.** The paper is education research. If you need it to be returnable in a particular unit of assessment, check this with your unit lead before submission."])
sec('4. Entries for the submission form')
bl(["Journal and section: Frontiers in Education. Suggested section: Digital Learning Innovations; alternative: Higher Education.",
    "Article type: Original Research.",
    f"Word count: {body_words:,} (limit 12,000). Abstract: {len(ms3.ABSTRACT.split())} words (limit 350). Tables and figures: {ms3.N_TABLES + ms3.N_FIGURES} (limit 15). Language: British English "
    "(stated on the first page).",
    f"Running title: {ms3.RUNNING}.",
    f"Keywords: {ms3.KEYWORDS}.",
    "If the title is judged too long, a shorter alternative that makes the same claim is: “Students who rate ChatGPT’s information as reliable more often reject than share the concern that it "
    "might mislead”.",
    "Funding: none. Conflict of interest: none. Ethics: secondary analysis of open anonymised data (statement in the manuscript).",
    "Reviewers: if the form asks for suggestions, propose researchers who work on trust in and over-reliance on generative AI in education and on cross-national survey methods, from "
    "institutions other than the authors’, with no recent co-authorship."])
sec('5. Alternative text for the figures')
lv = ms3.lv
bl([f"Figure 1: Stacked horizontal bars showing responses from strongly disagree to strongly agree to the statement that ChatGPT might mislead with inaccurate information, for all users and for "
    f"students with high, intermediate and low ratings of the reliability of ChatGPT’s information, in each of two surveys. In the high-reliability group about "
    f"{HR['1']['disagree']['pct']:.0f}% disagree and {HR['1']['agree']['pct']:.0f}% agree; in the low-reliability group about two thirds agree.",
    f"Figure 2: Two-panel dot plot with confidence intervals for ten concerns about ChatGPT in two surveys. The left panel shows the difference between the high-reliability group and other "
    f"students in the percentage sharing each concern: about minus 20 points for the concern about misleading information and between minus 6 and plus 8 points for the other nine. The right "
    f"panel shows the difference in the percentage rejecting each concern: about plus 25 points for misleading information and mostly plus 5 to plus 15 points for the others.",
    f"Figure 3: Dot plot with confidence intervals showing, for six language versions of the questionnaire in two surveys, the percentage of students in the high-reliability group who share "
    f"and who reject the concern that ChatGPT might mislead. In the English, Spanish, Arabic, Italian and Turkish versions more students reject than share the concern, most markedly in "
    f"Arabic ({lv[('Arabic', '1')].reject:.0f}% and {lv[('Arabic', '2')].reject:.0f}% reject); in the small combined Hebrew and Japanese sample of the second survey more students share it."])
sec('6. What a demanding reviewer is likely to raise, and where the manuscript answers it')
bl(["*The two sets of items are near-opposites, so the association is trivial.* The manuscript says so (Sections 2.4, 3.2, 4.1 and 4.6) and reports the association as moderate, not as a "
    "discovery. What it offers is the joint distribution, the comparison with nine other concerns and the heterogeneity. Do not strengthen this wording in revision.",
    "*The outcome is one agreement item about a concern.* Stated in the Methods and as the first limitation. The manuscript does not claim to measure knowledge, calibration or behaviour.",
    "*The analysis was not pre-registered and was specified after the data had been seen.* Stated in the abstract, Section 2.4 and the limitations. The two surveys are described as showing "
    "stability, not replication, because they share a recruitment network and many institutions.",
    "*Convenience samples; dominated by a few countries.* Section 2.1 gives the concentration figures; results by language version and country are in Figure 3 and Supplementary Tables S13 "
    "and S15; no population claims are made.",
    "*Response styles.* Section 3.4 and Supplementary Table S12 show that the direction holds in every third of three indices and that the strength does not.",
    "*The policy association is not causal.* Section 3.7 shows that students of the same institution disagree about whether a policy exists and that the association is only partly specific; "
    "Section 4.3 draws no causal conclusion.",
    "*Measurement equivalence across languages was not tested.* Acknowledged (Sections 3.8 and 4.6). With single items it cannot be tested; if a reviewer insists, the only honest answer is "
    "the stratified results already reported.",
    "*Why keep the profile analysis at all?* Because it was registered. If a reviewer asks for it to be removed from the main text, Section 3.9 can be cut to two sentences; everything is in "
    "Supplementary Material 2."])
sec('7. Weaknesses that remain')
bl(["The core finding is modest. After the corrections it reads: a moderate negative association between two near-opposite judgements, in convenience samples, with a clear pattern in the "
    "joint distribution. Frontiers reviews for soundness and not for novelty, which suits this manuscript, but a reviewer may still judge the contribution small.",
    "Nothing in the data can show what students do with ChatGPT’s output. Any sentence in a revision that moves from stated concern to behaviour will be challenged, rightly.",
    "The history of the project (a failed registered analysis, two earlier versions, a rejection) is disclosed. Some reviewers will count the disclosure in the manuscript’s favour and some "
    "against it. Removing the disclosure would be worse, because the history is public."])
D.save(f'{OUTD}/Submission_Guide_for_authors.docx')
print('front matter saved | contribution words', len(CTF.split()))
