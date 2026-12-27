"""Build synchronized PDF and offline HTML from aggregated results.
Narrative is specific to the reviewed release. Reassess it if the inputs change."""
import base64,io,csv,json,html,hashlib
from pathlib import Path
from PIL import Image
from reportlab.pdfgen import canvas
from reportlab.lib.colors import HexColor as color
from reportlab.lib.utils import simpleSplit,ImageReader
def read(n):
    with open('results/'+n+'.csv',encoding='utf8') as f:return list(csv.DictReader(f))
E={(r['specification'],r['estimand'],r['outcome']):r for r in read('effects')}
def fmt(x,d=1,f=1000):return f'{f*float(x):.{d}f}'
def ci(k,s='adjusted',m='ITT',d=1,f=1000):
    r=E[s,m,k];v,l,u=[fmt(r[j],d,f) for j in ['estimate','lower','upper']]
    return f'{v} ({l} to {u})'
def val(k,s='adjusted',m='ITT',d=1,f=1000):return fmt(E[s,m,k]['estimate'],d,f)
def mat(k,s='adjusted',m='ITT'):
    return [fmt(E[s,m,k][j],1) for j in ('estimate','se','lower','upper')]
def obs(k,g):
    return next(t for t in read('observed') if t['offer']==str(g) and t['outcome']==k)
def ctr(k,g):return f"{int(obs(k,g)['total']):,}"
def weighted(k,g):return fmt(obs(k,g)['mean'])
ref={(a['quantity'],a['statistic']):a for a in read('comparison')}
rep=lambda n:float(ref[n,'estimate']['public_use'])
marg=read('coarsening')[0]
check=read('R_checks')
eq=sum(int(r['values']) for r in check)
maxdiff=max(float(r['max_error']) for r in check)
first=read('first_stages')[0]
lock=json.loads(Path('evidence/protocol_lock.json').read_text())
assert len(E)==73 and val('R')=='40.7' and val('R_minus_A')=='22.5' and eq==435
pages=[]
def page(label,title,lead):
    global body
    body=[]
    pages.append((label,title,lead,body))
def item(kind,*args):body.append((kind,args))
def head(s):item('h',s)
def p(s):item('p',s)
def box(s):item('b',s)
def table(c,rows,width):item('t',[c]+rows,width)
def fig(file,alt):item('img','figures/'+file+'.png',alt)
def foot(s):item('small',s)
title='Medicaid access and repeat emergency department use'
page('Policy findings',title,'Evidence from Oregon’s 2008 health insurance lottery and twelve Portland-area hospitals')
item('hero',val('R'),'additional second through fifth visits per 1,000 adults','95% interval from 16.7 to 64.8   /   effect of lottery selection')
p('When Oregon selected someone on the waiting list, the household could apply for Medicaid. This study asks whether the opportunity changed the number of adults using an emergency department (ED) and the number of visits beyond their first.')
head('What changed during follow-up')
table(['Per 1,000 adults','Estimate','SE','Lower','Upper'],[[name]+mat(k) for name,k in [('Adults with a visit','A'),('Visits two through five','R'),('Total through five','T'),('Repeat minus first','R_minus_A')]],[.40,.18,.12,.15,.15])
foot('Adjusted selection effects with household-clustered 95% intervals. Totals add before rounding. The last row is a secondary contrast. Post-review counting limits appear on pages 12–14. Sources are on page 15.')
box('Repeat visits increased under all three adjustment choices. The evidence that they increased more than first visits was sensitive to adjustment. Both alternative intervals and all twelve post-review simultaneous intervals for the gap included zero.')
p('Among 24,646 adults, selection raised the probability of any Medicaid coverage by 24.64 percentage points. The randomized comparison concerns the chance to apply. Interpreting it as an effect of coverage requires further assumptions.')
foot('Retrospective reanalysis   /   22,188 households   /   March 2008 to September 2009')
page('Design and population','Who entered the comparison?','The administrative cohort was defined by residence at lottery sign-up. It includes people who recorded no visit.')
head('From the waiting list to the study sample')
table(['Source or restriction','Persons','Interpretation'],[
['Study lottery list','74,922','29,834 selected across Oregon'],
['State coverage records','74,922','One match per study-list key'],
['Outside ED sample','50,276','Excluded geographically'],
['ED study sample','24,646','22,188 household clusters'],
['Selected','9,626','Opportunity to apply'],
['Unselected','15,020','Access through other routes possible']],[.37,.16,.47])
p('The research team used statewide discharge patterns to identify 70 ZIP codes where the twelve hospitals accounted for at least 98% of the relevant admissions measure. The geographic proxy cannot guarantee complete visit capture. Moving, using other hospitals or differential record linkage could affect the estimates.')
head('An individual draw with household consequences')
p('Oregon drew names in several waves. Each listed person provided another chance for the household to be selected. Everyone in a selected household shared the opportunity. The analysis retains individuals, controls for the original number listed and allows their errors to be correlated within household.')
p('In 374 study-list households the recorded number listed differs from the retained household headcount. Recounting members after geographic restriction would further alter the assignment variable. All three recorded size categories contain both arms.')
box('The window begins March 10, 2008, the first notification date for anyone, and ends September 30, 2009. The time since an individual offer varies. All results concern this common period, without annualization.')
foot('Sources [1–4]. The initial universe is the published study list after the authors’ eligibility and record restrictions, rather than all original sign-ups.')
page('Measurement','Which visits can we count?','The public files protect high counts. Counting the first five visits limits reliance on the exact size of the upper tail.')
head('A first contact and up to four more')
p('Let V denote the number of recorded visits. The first contribution A is one when V is positive. T is the smaller of V and five. R equals T minus A. A person with three visits contributes one to A, two to R and three to T. An adult without visits contributes zero to all three.')
table(['Recorded visits','First  A','Repeat  R','Total  T'],[['0','0','0','0'],['1','1','0','1'],['3','1','2','3'],['5 or more','1','4','5']],[.4,.18,.22,.20])
head('Separate data protections from the research cap')
p('The paper truncated extreme counts before analysis. The public release additionally grouped high values. Numeric counts run from 0 to 22 in follow-up and 0 to 17 at baseline. The files also contain 24 and 12 blank counts, respectively. Every blank count has a positive any-use flag. Every visible numeric count agrees with its flag.')
p('The user guide describes right-tail censoring. The replication code explicitly includes censored prior counts in the five-or-more category. We extend this upper-bin interpretation to the study-period blanks and test how much it matters on page 8. No exact hidden frequency is recovered.')
box('R counts repeat visits per adult across the entire cohort. People who first entered the ED during follow-up can contribute repeat visits too. Comparing only users would condition on an outcome affected by the offer.')
foot('Source [1], user guide, ED codebook fields 3–6 and ed_prepare_data.do. Prior use covers January 1, 2007 through March 9, 2008.')
page('Validity checks','Why the raw comparison differs','Households with more people listed were more likely to receive an offer. The assignment mechanism matters even in a lottery.')
table(['Per 1,000 adults','No offer','Offer','Adjusted change'],[[name,weighted(k,0),weighted(k,1),val(k)] for name,k in [('Any Medicaid','D'),('Adults using an ED','A'),('Visits two through five','R'),('Total through five','T')]],[.40,.16,.15,.29])
p('The raw volume through five was slightly lower in selected households. Once adjusted for listed size alone, the estimated increase was 58.3 visits per 1,000. Adding prior utilization changed it to 58.9. Most of the reversal therefore occurs with adjustment for the lottery design.')
head('Checks using pre-lottery characteristics')
balance=read('balance')
table(['Size-adjusted difference','Estimate','Lower','Upper'],[[name]+[fmt(r[k],2,1 if i==1 else 100 if i!=6 else 1) for k in ['estimate','lower','upper']] for i,(r,name) in enumerate(zip(balance,['ED inclusion, pp','Birth year, years','Recorded female, pp','English preference, pp','First-day sign-up, pp','Prior ED use, pp','Prior count through 17']))],[.49,.19,.16,.16])
foot('pp = percentage points. ED inclusion uses all 74,922 adults. Other rows use the ED cohort. Intervals are pointwise 95%. Small effects can round to zero.')
p('The six baseline coefficients gave a joint household-clustered F of 1.42 on 6 and 22,187 degrees of freedom (p = 0.202). This checks observed differences only. Unobserved sorting, hospital capture and the exclusion restriction remain open questions.')
page('Principal analysis','First visits and later visits','The primary outcome counts second through fifth visits during the common observation period, with every lottery participant in the ED sample retained.')
fig('01_components','Adjusted effects on first, repeat and total visits. The repeat estimate is 40.7 per 1,000 adults.')
head('How the components fit together')
p('For every 1,000 adults, selection increased the number who reached the ED by 18.2. The model attributes another 40.7 visits to positions two through five. Together they give an increase of 58.9 recorded visits through five per 1,000. These are net average changes. They do not identify which adults would have visited under each assignment.')
p('The repeat contrast has standard error 12.3 per 1,000 and two-sided p = 0.00091. The estimate is larger than the first-visit contribution, but that ranking requires a separate comparison.')
box('The direct gap was 22.5 visits per 1,000 (95% interval 1.3 to 43.6). This secondary finding is less stable than the primary result. The adjustment checks on page 7 show why.')
foot('All components use identical rows and covariates. Their estimation errors are correlated. Separate interval widths cannot establish the difference between effects.')
page('Distribution','How far into the visit sequence?','Each threshold records whether an adult reached at least that many visits. An adult can contribute to multiple thresholds.')
fig('02_thresholds','Selection effects on the probabilities of reaching one, two, three, four and five visits. The fourth threshold interval crosses zero.')
head('From five probabilities to a count')
p('Add the first five threshold indicators for one adult and the result is that adult’s count through five. Common linear adjustment preserves the identity. Adding estimated changes for thresholds two through five therefore reconstructs the repeat-visit effect.')
p('The simultaneous intervals exclude zero for thresholds one, two, three and five. The interval for four includes zero. That pattern provides no evidence of a special jump at five. The probabilities are nested, while the differences between treatment arms need not be ordered.')
box('The first threshold and the first-visit contribution have the same point estimate. The interval here is wider because all five thresholds are considered together.')
foot('The five tests use Bonferroni adjustment. The displayed probabilities describe recorded use in the full cohort and cannot establish a particular return mechanism.')
page('Robustness','Which finding holds up?','The repeat contribution remains positive across the specified designs. The difference between repeat and first visits is more uncertain.')
fig('03_adjustment','Point estimates and intervals under three designs. Both alternative gap intervals include zero.')
head('Three ways to account for selection')
p('The main regression includes listed-size indicators, prior any use, prior count through five and a prior suppression indicator. The size-only model removes prior use controls. The person-share calculation averages within-size differences using the observed share of adults in each size category.')
p('In the size-only model the weight for a category is proportional to its number of adults times the variance of selection within that category. Single-entry households make up 79.7% of the adults and receive 78.4% of this regression weight.')
box('The point estimates for the gap are similar across specifications. Both alternative intervals cross zero. Treating one p-value just below 0.05 as decisive would overstate the evidence.')
foot('Each row uses 24,646 people and 22,188 households. The rows reuse the same outcomes. They are sensitivity checks, not independent replications.')
page('Measurement sensitivity','The cap changes the quantity','Visits after the fifth can matter for volume. Their contribution depends more heavily on how the public data preserve high counts.')
fig('04_caps','The repeat estimate grows as more visits are counted. Counts through 22 depend on how upper bins are treated.')
head('Visits outside the primary outcome')
p('Extending the cap from five to 22 adds an estimated 49.7 visits per 1,000, with a 95% interval from 13.1 to 86.4. This estimates a different outcome. The public bin at the top limits what can be said about total utilization. The analysis never extrapolates beyond it.')
head('What if all 24 blanks are ambiguous?')
p('The any-use flags establish at least one visit. Give each blank a repeat contribution anywhere from zero to four while holding the pre-period coding fixed. The sign of each regression weight determines which endpoint minimizes or maximizes the offer effect.')
box('Under this deliberately wide interpretation the adjusted repeat estimate ranges from 34.4 to 43.2 per 1,000. This is a range of point estimates across coding choices, not a confidence interval.')
foot('The calculation relaxes only follow-up suppression. It does not cover misclassification of visible counts, changes in geographic capture or sampling error.')
page('Coverage and identification','What did enrollment change?','The opportunity to apply was randomized conditional on the design. Actual enrollment also reflects eligibility, decisions and other routes into Medicaid.')
fig('05_coverage','Secondary coverage effects under instrumental-variable assumptions. Repeat visits increase by an estimated 165.2 per 1,000 compliers.')
head('First stage and instrumental variable')
p('Any Medicaid coverage occurred in 39.15% of selected adults and 15.13% of others. The common adjusted increase was 24.64 percentage points (95% interval 23.44 to 25.84). The clustered one-instrument F statistic was 1,623.3. A strong first stage cannot establish exclusion.')
p('Dividing the repeat-visit offer contrast by this take-up contrast gives 165.2 visits per 1,000 adults induced to enroll, with an interval from 68.2 to 262.3. This ratio agrees with a separate two-stage least squares fit. Individuals whose coverage changed cannot be identified.')
box('A local coverage interpretation requires that selection affect visits only through coverage and never discourage enrollment. Shared household decisions, information from applying or different coverage durations could invalidate that interpretation.')
foot('D includes any Medicaid program in the common window. The codebook and actual analysis variable support September 30, 2009, resolving a conflicting July reference in the appendix.')
page('Published comparison','What could be reproduced?','The binary utilization results agree at the article’s reported precision. Privacy protection limits agreement on visit counts.')
pairs=[('coverage_design','First stage, pp',100,1),('any_control','Any use, control %',100,1),('any_itt','Any use, offer pp',100,3),('any_iv','Any use, coverage pp',100,1),('count_control','Visits, control mean',1,3),('count_itt','Visits, offer',1,3),('count_iv','Visits, coverage',1,3)]
table(['Quantity','Source','Published','Reanalysis'],[[label,ref[k,'estimate']['source'],fmt(ref[k,'estimate']['published'],d,f),fmt(rep(k),d+1,f)] for k,label,f,d in pairs],[.42,.16,.19,.23])
foot('S tables refer to [4]. Table 2 is from [3]. The reanalysis count uses a cap of 22. These outcomes and controls differ from the common five-visit analysis.')
head('Keep the original adjustment sets separate')
p('The article used the prior version of each outcome. The prior-any model gives a first stage of 24.61 points and an offer effect of 1.716 points. The common extension controls also include baseline volume and its suppression flag. That model gives an offer effect of 1.823 points on any use.')
p('In the article-style count fit the prior count is restricted to 17 with a suppression indicator. The offer estimate was 0.1028 visits (SE 0.0269). Requiring visible counts in both periods left 24,615 adults and yielded 0.0956 (SE 0.0265). This latter sample depends on the outcome. It is a measurement diagnostic only.')
box('Thirteen of 21 reference estimates and standard errors matched at printed precision. All eight discrepancies involved counts. Censoring and prior-count handling are plausible sources. The unavailable original counts prevent a definitive attribution.')
foot('Detailed benchmarks, including standard errors, are in results/comparison.csv. No specifications were selected by agreement with the publication.')
page('Econometric methods','Estimation and uncertainty','One set of rows and adjustment variables makes the component estimates additive and gives the comparison a well-defined covariance.')
head('The person-level regression')
p('For each outcome, fit a linear regression on the household offer indicator and the controls on page 7. A full set of category indicators supplies the intercept. All adults receive unit weight. Conditional randomization and common support motivate the adjusted offer comparison. Under heterogeneity the regression emphasizes strata with more assignment variation.')
head('Variance of the components')
p('Residualize the offer against controls. Divide the residuals by their inner product with the offer. Each adult’s resulting weight multiplies the outcome residual. Sum these products within households. Cross-products of the household vectors give a joint covariance, scaled by G/(G - 1) times (n - 1)/(n - k). Here G is households, n is adults and k counts model columns.')
p('For a direct difference, add the two variances and subtract twice the covariance. For a sum, add twice the covariance. Use the t distribution with G - 1 degrees of freedom. The repeat outcome alone is primary. Secondary comparisons use nominal two-sided 95% intervals except for the five-threshold families.')
head('Estimating the effect of coverage')
p('Instrument the coverage indicator with the offer, including the same controls as exogenous regressors. In the just-identified model, the reduced form divided by the first stage equals the instrumental-variable coefficient. The ratio variance includes the covariance between both fitted effects. Compare this with a household sandwich based on structural residuals.')
box('When take-up effects differ, the local coverage contrast gives greater weight to strata with stronger enrollment responses in addition to the regression’s assignment weights. It need not describe all uninsured adults.')
foot('The protocol specified weak-instrument-robust inversion if the clustered first-stage statistic fell below 10. It did not. Instrument strength is separate from instrument validity.')
# The supplementary calculations were locked separately after review.
with open('supplement/results/cap_effects.csv',encoding='utf8') as f:
    caps={(r['specification'],int(r['cap']),r['component']):r for r in csv.DictReader(f)}
assert len(caps)==48
models=[('adjusted','Adjusted'),('design','Size only'),('person_share','Person shares')]
def display(r,k):return f"{float(r[k]):.2f}"
def pair(r):return display(r,'estimate')+' ('+display(r,'cluster_se')+')'
def limits(r,family=False):
    key='_family95' if family else '95'
    return '['+display(r,'lower'+key)+', '+display(r,'upper'+key)+']'
def gaprows():
    return [[str(k),lab,display(r,'estimate'),display(r,'cluster_se'),limits(r),limits(r,True)]
      for k in range(2,6) for sp,lab in models for r in [caps[sp,k,'gap']]]
gaphead=['Cap','Model','Gap','SE','Pointwise 95%','Simultaneous 95%']
assert len(gaprows())==12
assert [x[2] for x in gaprows()[::3]]==['-3.24','7.05','14.38','22.48']
assert all(float(r['lower95'])>0 for (_,_,key),r in caps.items() if key=='repeat')
assert all(float(r['lower_family95'])<0<float(r['upper_family95']) for (_,_,key),r in caps.items() if key=='gap')
page('Post-review supplement','Does the counting limit matter?','The primary study counts up to five visits. After review we examined the same adults with limits of two, three, four and five. The original analysis remains fixed.')
fig('06_counting_limits','Twelve repeat-minus-first estimates. The adjusted gap changes from -3.24 through +7.05 and +14.38 to +22.48 per 1,000. Every simultaneous interval includes zero.')
head('Why the gap changes')
p('At a cap of two the comparison is second visits minus first visits. At five it compares up to four repeat visits with one first visit. Each step changes the estimand by adding the effect on reaching the next visit. No adults enter or leave the calculation.')
box('All twelve repeat contributions had positive pointwise intervals. Only the adjusted five-visit gap had a pointwise interval above zero. None of the twelve gaps excluded zero with simultaneous intervals.')
foot('These exploratory effects concern the opportunity to apply. They measure aggregate contributions across all study adults. They cannot identify whose behavior changed or whether a visit was necessary.')
page('Post-review supplement','How volume accumulates','The unit is visits per 1,000 study adults. Each result is the change with lottery selection. Parentheses contain household-clustered standard errors. Brackets give pointwise 95% intervals.')
head('First visits are the same at every counting limit')
table(['Model','First visits (SE)','Pointwise 95%'],[[lab,pair(caps[sp,2,'first']),limits(caps[sp,2,'first'])] for sp,lab in models],[.37,.30,.33])
head('Repeat and total contributions')
table(['Cap','Model','Repeat (SE)','95% interval','Total (SE)','95% interval'],
 [[str(k),lab,pair(a),limits(a),pair(tot),limits(tot)] for k in range(2,6) for sp,lab in models
 for a,tot in [(caps[sp,k,'repeat'],caps[sp,k,'total'])]],[.075,.17,.177,.2,.178,.2])
foot('Adjusted uses the common prior-use and listed-size controls. Size only uses design indicators. The person-share model averages size-specific effects in proportion to the number of adults. No adjustment changes with the cap. Values add before rounding.')
p('In the adjusted model, the estimated effect on reaching a second visit was 14.99 per 1,000. Adding the third, fourth and fifth thresholds contributed another 10.29, 7.34 and 8.10, respectively. The sum reproduces the primary repeat estimate of 40.71 before rounding.')
foot('First visits also count adults reaching any visit. Repeat and total columns are cumulative, never conditional on post-lottery ED use. Their pointwise intervals are separate from the five-threshold family on page 6.')
page('Post-review supplement','Is the repeat contribution larger?','Subtracting the first-visit effect from the repeat effect gives the gap. Positive values mean a larger repeat contribution. All estimates and standard errors are per 1,000 adults.')
table(gaphead,gaprows(),[.08,.185,.108,.1,.243,.284])
head('One family of twelve comparisons')
p('Each contrast uses the original joint household covariance. Gap variance equals the two component variances minus twice their covariance. We used 22,187 degrees of freedom. The two-sided t multiplier was 1.960071 for individual intervals and 2.865558 for Bonferroni intervals covering all twelve gaps at 95%.')
p('The adjusted five-visit estimate is 22.48. Its pointwise interval runs from 1.35 to 43.62. Across the full family its interval runs from -8.42 to 53.38. Allowing for multiple comparisons leaves the ordering uncertain. This does not establish that the two contributions are equal.')
box('This question arose during review. All four adjusted gaps and eight pointwise endpoints agreed with the known reviewer values at two decimals. The comparison cannot serve as a new confirmatory test.')
foot('Python applied matrix contrasts. R independently accumulated variances and covariances. All 408 numeric checks passed. The supplement used only accepted aggregates. No model was refitted and no counting limit was selected by significance.')
page('Audit and scope','What the evidence supports','The opportunity to apply increased recorded repeat visits under all three specifications. These data cannot tell us whether the additional care was necessary or beneficial.')
head('Independent computation')
p(f'Python linked the source tables and fitted the models. R read the original Stata files independently, matched keys and used QR projections, household sums and structural IV errors. Across {eq} numerical comparisons the largest absolute discrepancy was {maxdiff:.2g}, below the prespecified tolerance of 1e-8.')
p('A standard-library check reconstructs 73 offer and coverage estimates, their standard errors and interval endpoints from aggregate estimates and joint covariance. This checks the published arithmetic. Full verification of the underlying observations needs authorized access to the data.')
head('Interpretation and scope')
p('This is a retrospective study with known historical benchmarks and an internally recorded protocol. The ED cohort consists of waiting-list adults in an urban hospital catchment. The results cannot establish the effect of a current Medicaid policy, the welfare consequences of extra visits or changes in spending, health or medical urgency.')
head('Sources and credit')
foot('[1] Amy Finkelstein. Oregon Health Insurance Experiment Public Use Data, 2013. NBER. DOI 10.60592/rx0z-sp89. Includes the user guide, codebooks and public replication programs.')
foot('[2] Oregon Health Insurance Experiment. Evidence from Emergency Department Data. Analysis plan archived March 6, 2013.')
foot('[3] Taubman SL, Allen HL, Wright BJ, Baicker K, Finkelstein AN. Medicaid increases emergency-department use. Evidence from Oregon’s Health Insurance Experiment. Science 343, 263–268 (2014). DOI 10.1126/science.1246183.')
foot('[4] Supplementary materials to [3], especially Tables S2, S6, S7, S8 and S16. Linked references and the measurement audit are in docs/Sources.md.')
foot('The owner directed the study and retains responsibility. ChatGPT assisted with planning. Codex implemented and checked the analysis and prepared this report. ChatGPT assisted with separate review of the primary science and aggregates. No external peer review or independent record-level review by ChatGPT is claimed.')
# Print and browser editions share every body element.
out=Path('report')
W,H=612,792
L=46
width=W-2*L
navy='#142F48';teal='#006F68';ink='#203B4C';muted='#455F70';sand='#F0F5F5';rust='#AB512E'
c=canvas.Canvas(str(out/'Study.pdf'),pagesize=(W,H),invariant=1,pageCompression=1)
c.setTitle(title)
c.setAuthor('Study 10 | Research portfolio')
def text(x,y,s,font='Helvetica',size=10,clr=ink,align='left'):
    c.setFillColor(color(clr));c.setFont(font,size)
    (c.drawString if align=='left' else c.drawRightString)(x,H-y,s)
def rect(x,y,w,h,col):
    c.setFillColor(color(col));c.rect(x,H-y-h,w,h,stroke=0,fill=1)
esc=html.escape
style="""*{box-sizing:border-box}body{background:#eaf0f1;margin:0;color:#203b4c;font:17px/1.55 system-ui,sans-serif}nav{background:#142f48;color:white;padding:12px 4vw;text-align:center;font-size:.89rem}nav a{color:#fcfbf9;display:inline-block;padding:.25rem .52rem}a:focus-visible{outline:3px solid #ffa659}section{background:white;max-width:880px;margin:25px auto;padding:clamp(15px,5vw,55px);border-top:6px solid #00776d}header{font-weight:bold;letter-spacing:.09em;text-transform:uppercase;font-size:.77rem;color:#006f68}h1,h2{font:700 clamp(1.9rem,4.3vw,2.9rem)/1.11 Georgia,serif;color:#142f48;margin:.6em 0 .35em}h3{margin:1.4em 0 .35em;color:#006f68}p{margin:.55em 0 1em}.lead{font-size:1.15em;color:#455f70}.hero{background:#142f48;color:white;padding:1em 1.2em;margin:1em 0}.hero strong{display:block;color:#81e6cd;font:700 3.5rem Georgia}.hero span{display:block;font-size:.84em}.b{background:#eaf5f3;border-left:4px solid #00776d;padding:1em;font-weight:550}.small,footer{font-size:.87em;color:#455f70}footer{border-top:1px solid #bfd0d1;margin-top:2.4em;padding-top:.7em}footer a{color:#00665f}table{width:100%;border-collapse:collapse;font-variant-numeric:tabular-nums;font-size:.9rem}th,td{text-align:right;padding:.62em .44em}th:first-child,td:first-child{text-align:left}th{background:#142f48;color:white}tr:nth-child(even){background:#f0f5f5}.wrap{overflow-x:auto;margin:1em 0}img{display:block;width:100%;height:auto;margin:1.45em auto}details{margin:1em 0;color:#34546a}summary{cursor:pointer;color:#00665f}@media(max-width:540px){body{font-size:16px}td,th{font-size:13px;padding:.5em .28em}section{margin:12px auto}.wrap{border-bottom:1px solid #d9e4e4}}@media print{nav,footer a,details{display:none}section{break-before:page;margin:0;padding:15px}section:first-of-type{break-before:auto}body{font-size:11pt}img{max-height:290px;object-fit:contain}}"""
web=['<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>'+esc(title)+'</title><style>'+style+'</style><body><nav id="top" aria-label="Contents">STUDY 10 · v1.0 &nbsp; '+''.join(f'<a href="#p{i}" title="{esc(x[0])}">{i:02d}</a>' for i,x in enumerate(pages,1))+'</nav><main>']
def para(s,font,pt,lh,clr,left=0,w=width):
    global y
    for line in simpleSplit(s,font,pt,w):
        text(L+left,y+pt,line,font,pt,clr);y+=lh
def htable(rows):
    return '<div class="wrap" tabindex="0"><table>'+''.join('<tr>'+''.join('<'+tag+'>'+esc(t)+'</'+tag+'>' for t in row)+'</tr>' for i,row in enumerate(rows) for tag in ['td' if i else 'th'])+'</table></div>'
for i,(label,name,lead,body) in enumerate(pages,1):
    c.bookmarkPage('p'+str(i));c.addOutlineEntry(label,'p'+str(i))
    rect(0,0,W,6,teal)
    text(L,38,'HEALTH ECONOMICS     /     OREGON', 'Helvetica-Bold',9,teal)
    text(W-L,38,f'10     /     {label.upper()}','Helvetica-Bold',9,navy,'right')
    rect(L,51,width,.8,'#BDCDCF')
    y=67
    para(name,'Times-Bold',30 if i==1 else 26,32,navy)
    y+=9;para(lead,'Helvetica',12,16.2,muted);y+=16
    tag='h1' if i==1 else 'h2'
    web.append(f'<section id="p{i}"><header>{i:02d} &nbsp; / &nbsp; {esc(label)}</header><{tag}>{esc(name)}</{tag}><p class="lead">{esc(lead)}</p>')
    for typ,a in body:
        s=a[0]
        if typ=='hero':
            rect(L,y,width,104,navy)
            text(L+16,y+46,s,'Times-Bold',44,'#81E6CD')
            text(L+17,y+69,a[1],'Helvetica-Bold',14,'#FFFFFF')
            text(L+17,y+88,a[2],'Helvetica',10,'#DBE6EC')
            y+=119;web.append(f'<div class="hero"><strong>{s}</strong>{a[1]}<span>{a[2]}</span></div>')
        if typ in ('h','p','small','b'):
            if typ=='h':
                y+=4;para(s,'Helvetica-Bold',12,16,teal);y+=4
            if typ=='p':para(s,'Helvetica',11,15.2,ink);y+=11
            if typ=='small':para(s,'Helvetica',9.4,12.5,muted);y+=8
            if typ=='b':
                linecount=len(simpleSplit(s,'Helvetica-Bold',10.6,width-29))
                boxheight=23+14.5*linecount
                rect(L,y,width,boxheight,'#EAF5F3');rect(L,y,3,boxheight,teal)
                y+=10;para(s,'Helvetica-Bold',10.6,14.5,navy,14,width-29);y+=25
            tag='h3' if typ=='h' else 'p'
            web.append(f'<{tag} class="{typ}">{esc(s)}</{tag}>')
        if typ=='t':
            rows,fr=a
            for j,row in enumerate(rows):
                rect(L,y,width,22,navy if j==0 else sand if j%2 else '#FFFFFF')
                x=L
                for q,(val0,f) in enumerate(zip(row,fr)):
                    face='Helvetica-Bold' if not j else 'Helvetica'
                    assert c.stringWidth(val0,face,9.6)<width*f-10,(val0,i)
                    text(x+7 if q==0 else x+f*width-7,y+14.6,val0,face,9.6,'#FFFFFF' if j==0 else ink,'left' if q==0 else 'right')
                    x+=f*width
                y+=22
            y+=11;web.append(htable(rows))
        if typ=='img':
            image=Image.open(s)
            height=width*image.height/image.width
            c.drawImage(ImageReader(image),L,H-y-height,width,height)
            y+=height+14
            encoded=base64.b64encode(Path(s).read_bytes()).decode()
            web.append(f'<img alt="{esc(a[1])}" src="data:image/png;base64,{encoded}">')
            if i==12:
                web.append('<details><summary>View figure values as a table</summary>'+htable([gaphead]+gaprows())+'</details>')
                continue
            keys={5:[('adjusted',k) for k in ['A','R','T','R_minus_A']],6:[('adjusted','ge'+str(j)) for j in range(1,6)],
                  7:[(sp,k) for k in ('R','R_minus_A') for sp in ('adjusted','design','person_share')],
                  8:[('adjusted',k) for k in ['repeat_cap3','R','repeat_released','above5_released']],9:[('adjusted',k) for k in ['A','R','T','R_minus_A']]}[i]
            labels={'A':'First','R':'Repeat','T':'Total','R_minus_A':'Gap','repeat_cap3':'Visits 2–3','repeat_released':'Visits 2–22','above5_released':'Visits 6–22'}
            tbl=[['Per 1,000','Estimate','SE','Lower','Upper']]
            for sp,k in keys:
                txt=labels.get(k,k.replace('ge','At least '))+(' / '+sp.replace('_',' ') if i==7 else '')
                tbl.append([txt]+mat(k,sp,'IV' if i==9 else 'ITT'))
            web.append('<details><summary>View figure values as a table</summary>'+htable(tbl)+'</details>')
    print(i,round(y))
    assert y<744,(i,y)
    rect(L,749,width,1,'#BDCDCF')
    text(L,768,'STUDY 10     /     OREGON HEALTH INSURANCE EXPERIMENT     /     v1.0','Helvetica-Bold',8,muted)
    text(W-L,768,f'{i:02d}    /    {len(pages)}','Helvetica-Bold',9,teal,'right')
    web.append(f'<footer>Oregon Health Insurance Experiment &nbsp; / &nbsp; <a href="#top">Contents</a></footer></section>')
    c.showPage()
c.save()
Path('report/Study.html').write_text(''.join(web)+'</main></body></html>',encoding='utf-8')

