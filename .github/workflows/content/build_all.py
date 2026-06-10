#!/usr/bin/env python3
"""
Build the complete content spreadsheet and JS data module
from the AI Transition Explorer prototype.
"""
import json
import openpyxl
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter

# ═══════════════════════════════════════
# ALL CONTENT DATA
# ═══════════════════════════════════════

COUNTRIES = {
    'japan':     {'name':'JAPAN','label':'\u65E5\u672C','pop2036':'118M','employment2036':'43%','lat':36,'lng':138},
    'germany':   {'name':'GERMANY','label':'DE','pop2036':'82M','employment2036':'48%','lat':51,'lng':10},
    'australia':  {'name':'AUSTRALIA','label':'AU','pop2036':'28M','employment2036':'45%','lat':-25,'lng':134},
    'us':        {'name':'UNITED STATES','label':'US','pop2036':'345M','employment2036':'42%','lat':38,'lng':-97},
    'china':     {'name':'CHINA','label':'\u4E2D\u56FD','pop2036':'1.38B','employment2036':'44%','lat':35,'lng':104},
}

THEMES = {
    'japan':    {2036:'OLDEST SOCIETY. FASTEST ADOPTION.',2046:'EARLY AGI MEETS DEMOGRAPHIC CRISIS.',2066:'20 YEARS POST-AGI. WHAT ENDURES?'},
    'germany':  {2036:'INDUSTRIAL HEARTLAND. INSTITUTIONAL TEST.',2046:'CO-DETERMINATION IN THE AGI ERA.',2066:'BEYOND ARBEIT. BEYOND MITTELSTAND.'},
    'australia': {2036:'IMPORTS ITS AI. EXPORTS ITS MINERALS.',2046:'MIDDLE POWER. GREATER INTELLIGENCE.',2066:"THE LUCKY COUNTRY'S FINAL TEST."},
    'us':       {2036:"BUILT THE REVOLUTION. CAN'T CONTROL IT.",2046:'THE RECKONING. DID THE BET PAY OFF?',2066:'DEMOCRACY AND SUPERINTELLIGENCE.'},
    'china':    {2036:"THE OTHER SUPERPOWER. THE PARTY'S GAMBLE.",2046:'1.18 BILLION IN TRANSITION.',2066:'WHAT IS CHINA WHEN NATIONS ARE OPTIONAL?'},
}

BRIEFINGS = {
    'japan': "You are entering Japan in 2036 \u2014 the world\u2019s oldest society at the leading edge of AI transformation.\n\nWith a median age of 51 and a workforce shrinking by half a million annually, Japan has become the world\u2019s laboratory for AI and robotics integration. Factories were automated decades ago. Now automation reaches offices, hospitals, and homes.\n\nThe question is no longer whether machines will do human work, but what humans will do instead.",
    'germany': "You are entering Germany in 2036 \u2014 the industrial heartland of Europe, facing a transformation that strikes at the core of its post-war identity.\n\nGermany built prosperity on making things. The Mittelstand \u2014 family-owned SMEs \u2014 was the backbone. AI threatens the entire knowledge culture of the master craftsman.\n\nGermany carries a unique inheritance: Mitbestimmung, co-determination. Workers sit on corporate boards. Any AI transition must be negotiated, not imposed.",
    'australia': "You are entering Australia in 2036 \u2014 a nation confronting the end of assumptions that sustained a century of prosperity.\n\nAustralia\u2019s wealth came from what lay beneath the ground and from selling education and lifestyle. The Lucky Country label faces its ultimate test.\n\nBetween economic dependence on China and security dependence on the US, with the world\u2019s most successful multicultural experiment and an unresolved relationship with First Nations peoples, Australia must navigate transformation it didn\u2019t create.",
    'us': "You are entering the United States in 2036 \u2014 the nation that built the AI revolution and now struggles to survive what it created.\n\nAmerica houses the companies that developed artificial intelligence, the universities that incubated it, and the capital markets that funded it. Now it faces transformation with the developed world\u2019s thinnest safety net.\n\nThe world\u2019s richest country has always believed markets would adjust. AI is about to test that belief to destruction.",
    'china': "You are entering China in 2036 \u2014 the world\u2019s second AI superpower, navigating transformation under conditions unlike any other nation.\n\nChina\u2019s 1.38 billion people face AI disruption while their government operates without electoral accountability. The Party\u2019s legitimacy depends on delivery, not consent.\n\nThe demographic crisis is acute \u2014 aging faster than it got rich. The rivalry with America shapes every external choice.",
}

# Node format: (title, subtitle, situation, [(optLetter, label, description, consequence), ...])
def node(title, sub, sit, a, b, c, d):
    return {'title':title,'sub':sub,'situation':sit,'options':{'A':a,'B':b,'C':c,'D':d}}

def opt(label, desc, cons):
    return {'label':label,'description':desc,'consequence':cons}

NODES = {
'japan': [
node('THE COMPENSATION QUESTION','Supporting displaced workers','Yamamoto Takeshi, 54, worked at Mitsubishi Electric for 23 years. His entire department was eliminated \u2014 the work now handled by AI. This year, 1.2 million Japanese workers face displacement. The government must decide how to support them.',
    opt('UNIVERSAL BASIC INCOME','\u00A5150,000/month for every adult. Funded by automation levy. Material security for all, but questions of purpose remain.','The payment covers basics but not mortgages. Stigma proves complex \u2014 everyone receives it, yet those who only receive it feel the old judgments.'),
    opt('TARGETED TRANSITION SUPPORT','Generous 5-year support at 70% salary, tied to retraining. Maintains work incentive but programs struggle to keep pace.','Case workers are overwhelmed \u2014 340 cases each. Retraining programs teach skills for jobs that may not exist. Some cycle through multiple certificates.'),
    opt('LET MARKETS ADJUST','Minimal intervention. Trust corporations and workers to adapt. Lower fiscal burden but risk of severe hardship.','Severance covers four months. Unemployment benefits last six. Yamamoto is 54, specialized in work AI does better, competing with thousands in identical positions.'),
    opt('CONTRIBUTION-BASED INCOME','Support tied to recognized contributions: caregiving, community service, cultural preservation. Maintains purpose.','Yamamoto studies the categories. "Education support" catches his eye. His new contribution card arrives: Systems Thinking Educator. Purpose returns.')),
node('THE CARE ROBOT QUESTION','Japan-specific: elderly care','Tanaka Keiko is 91. Her children live three hours away. Japan now has 1.3 workers per retiree. Robots can assist with bathing, medication, mobility, and conversation. But her daughter asks: is this what we want for our parents?',
    opt('ROBOT-PRIMARY CARE','Robots handle routine care; humans supervise remotely. Solves the labor shortage but raises questions about what care means.','Keiko adjusts faster than expected. Her daughter visits monthly instead of weekly. Some residents haven\u2019t spoken to a person in weeks.'),
    opt('ROBOT-ASSISTED CARE','Robots handle physical tasks; humans handle connection. Expensive but preserves the human dimension.','The coexistence model becomes Japan\u2019s standard. Robots take the breaking work. Human aides say: "I can finally do what I trained for \u2014 actually being with people."'),
    opt('HUMAN-PRIMARY CARE','Technology assists with monitoring only. Direct care remains human. Care worker salaries triple.','Care becomes prestigious but costs are immense. Even with better conditions, there aren\u2019t enough workers. Waiting lists grow.'),
    opt('COMMUNITY CARE REVIVAL','Multi-generational housing and neighborhood cooperatives. Rebuild distributed care networks.','Neighbors checking on neighbors, shared meals, distributed responsibility. It works in some communities. In others, the social fabric is too thin.')),
node('THE MEANING QUESTION','Purpose when work disappears','Sato Hiroshi, 58, was a salaryman for 31 years. Japan\u2019s ikigai crisis has a clinical name: mokutekis\u014Dshitsu. Suicide rates among early retirees climbed 23%. The hikikomori phenomenon has doubled.',
    opt('REDEFINE WORK','Expand what counts as valuable work beyond economic production. Care, creativity, community \u2014 all recognized.','New categories of valued contribution emerge. Some find purpose in care work, teaching, restoration. Others find the redefinition feels forced.'),
    opt('EMBRACE LEISURE','Accept that work\u2019s era has ended. Invest in cultural infrastructure, recreation, arts.','Those with education flourish. Those without structure drift. A class divide in meaning-making emerges.'),
    opt('STRENGTHEN COMMUNITY','Purpose through belonging. Invest in community institutions, neighborhood groups, civic participation.','Community centers become hubs. Volunteer rates rise. The lonely find connection. But for achievement-oriented people, community feels small.'),
    opt('SPIRITUAL REVIVAL','Support contemplative and religious institutions. Purpose through transcendence.','Temple attendance rises for the first time in decades. New spiritual movements emerge. But younger generations are skeptical.')),
node('THE GOVERNANCE QUESTION','Who controls the algorithms?','AI systems now decide loan approvals, job screening, surgery wait times, and news feeds. These decisions were once made by humans accountable to other humans. Now they\u2019re made by algorithms.',
    opt('PUBLIC OVERSIGHT','Strong regulation, algorithmic audits, transparency requirements. Democratic accountability.','Regulatory agencies hire thousands of AI auditors. Companies complain of slow innovation. But citizens can challenge algorithmic decisions.'),
    opt('INDUSTRY SELF-REGULATION','Trust AI companies to govern responsibly. Light-touch preserves innovation speed.','Major firms publish ethics guidelines. Without enforcement, the most responsible firms are disadvantaged.'),
    opt('TECHNOCRATIC GOVERNANCE','Expert agencies with significant authority, insulated from politics.','A new AI Authority gains power. Technically sound but democratically unaccountable. Citizens feel governed by systems they can\u2019t influence.'),
    opt('DISTRIBUTED GOVERNANCE','Open-source AI, decentralized systems, community governance.','Open-source alternatives emerge. Communities develop local AI policies. Innovation is messy but democratic.')),
node('THE IMMIGRATION THRESHOLD','Japan-specific: the closed door','Japan has maintained one of the world\u2019s most restrictive immigration regimes while facing severe labor shortages. The traditional response \u2014 robots instead of immigrants \u2014 can\u2019t solve everything.',
    opt('SIGNIFICANT OPENING','Major policy shift accepting cultural change for economic necessity. Immigration quotas quadruple.','Japanese society begins to change. New languages in schools, new faces in neighborhoods. Some communities adapt beautifully. Others resist.'),
    opt('SELECTIVE IMMIGRATION','Targeted worker visas for specific sectors. Managed integration with language requirements.','A careful middle path. Enough workers for critical gaps. Integration programs show results. But numbers may not be enough.'),
    opt('GUEST WORKER PROGRAM','Temporary workers with no path to citizenship. Labor without belonging.','Workers from Southeast Asia fill gaps but live apart. Social tension grows at the margins.'),
    opt('MAINTAIN CLOSURE','Double down on automation. Preserve cultural homogeneity at cost of demographic decline.','Robots multiply. The population shrinks. Some towns become ghost communities. Japanese identity remains intact \u2014 for those who remain.')),
node('THE GLOBAL QUESTION','Between allies and trading partners','AI development is global but governance remains national. Japan sits between its US security alliance and economic interdependence with China.',
    opt('MULTILATERAL COORDINATION','Support international AI governance frameworks. Rules-based order for the AI age.','Japan champions a UN AI governance body. Progress is slow but real. Small nations gain voice.'),
    opt('COALITION OF DEMOCRACIES','Align with democratic allies on AI standards. Values-based technology governance.','Japan deepens ties with US, EU, Australia. But the bloc excludes nations home to most of humanity.'),
    opt('NATIONAL SOVEREIGNTY','Prioritize domestic AI capability and policy flexibility. Strategic independence.','Japan develops its own AI ecosystem. Costly but autonomous. Independence has a competitive price.'),
    opt('TECHNOLOGY SHARING','Advocate for AI transfer to developing nations. Global equity.','Japan shares tools with Pacific and ASEAN partners. Goodwill grows. Some technologies are adapted unexpectedly.')),
node('THE INEQUALITY QUESTION','Who owns the machines?','AI system owners are becoming extraordinarily wealthy. Japan\u2019s post-war middle-class society faces wealth concentration not seen since the zaibatsu era.',
    opt('AGGRESSIVE REDISTRIBUTION','Wealth taxes, automation levies, mandatory profit-sharing.','Tax revenues surge. Services improve. Some wealthy relocate. The social compact holds but capital is nervous.'),
    opt('SOVEREIGN WEALTH FUND','Public investment fund from AI profits with citizen dividends.','The fund grows rapidly. Annual dividends supplement income. Governance of the fund becomes politically charged.'),
    opt('PHILANTHROPIC RELIANCE','Encourage voluntary giving by the AI-wealthy.','Some billionaires give generously. Others don\u2019t. Dependency on private benevolence grows.'),
    opt('OWNERSHIP DEMOCRATIZATION','Distribute AI company shares broadly. Worker ownership.','New share schemes spread ownership. Corporate governance grows complex. Returns are shared more broadly.')),
node('THE IDENTITY QUESTION','Who are we without work?','The salaryman identity that defined postwar Japan is fading. When work no longer defines who we are, what does?',
    opt('CIVIC IDENTITY','Citizenship and democratic participation as primary identity markers.','Voter participation rises. Civic engagement becomes a status marker. But politics divides as much as it unites.'),
    opt('CULTURAL/ETHNIC IDENTITY','Being Japanese \u2014 language, customs, heritage \u2014 as anchor.','Cultural programs flourish. Traditional arts revive. But emphasis on ethnic identity sits uncomfortably with immigration choices.'),
    opt('CONTRIBUTION IDENTITY','Non-economic contributions as status markers. What you give, not what you earn.','Volunteer hours become social currency. Community builders gain status. But a new hierarchy of contribution emerges.'),
    opt('PLURAL IDENTITY','Embrace fluid, multiple, individually-chosen identities.','Some flourish with multiple identities. Others feel unmoored. Generational divides sharpen.')),
node('THE DEMOGRAPHIC CHOICE','Japan-specific: the shrinking nation','Japan\u2019s population will fall to 100 million by 2050, possibly 85 million by 2070. Even if fertility rose tomorrow, the decline is locked in.',
    opt('AGGRESSIVE NATALISM','Major incentives for childbearing. Free childcare, housing subsidies.','Birth rates tick up slightly. Cultural preferences run deep. The investment is enormous; the demographic impact modest.'),
    opt('MODERATE SUPPORT','Enhanced childcare and family support without coercion.','Conditions improve. Some couples who wanted children now can. The decline slows but doesn\u2019t reverse.'),
    opt('MANAGED DECLINE','Accept smaller population. Plan infrastructure for 90 million.','Cities consolidate. Rural areas are strategically managed. There\u2019s a strange relief in accepting reality.'),
    opt('TECHNOLOGICAL SOLUTIONS','Invest in reproductive technology and longevity research.','Longevity medicine advances. Living longer in a society without purpose creates its own challenges.')),
],
'germany': [
node('THE COMPENSATION QUESTION','Workers through transition','Klaus Weber spent 32 years at a Mittelstand firm. He earned his Meisterbrief at 24. Last year, the AI learned in six months what Klaus spent thirty years mastering. He is one of 2.3 million Germans in similar positions.',
    opt('STRENGTHEN KURZARBEIT','Extend short-work logic permanently. Workers stay employed as hours approach zero.','Klaus still goes to work, three days a week. Everyone performs theater \u2014 he supervises machines that don\u2019t need supervision.'),
    opt('UNIVERSAL BASIC INCOME','\u20AC1,400/month for all adults. Decouple income from employment entirely.','Klaus is arbeitslos. The money comes. But he wakes at 5:30 with nowhere to go. His Meisterbrief hangs at home now.'),
    opt('MASSIVE RETRAINING','Multi-year education programs. Germany\u2019s Bildung tradition applied to AI transition.','Klaus is a student again at 54. Some days he believes in it. Other days he suspects they\u2019re all being warehoused.'),
    opt('NEGOTIATE TRANSITION','All AI adoption negotiated through works councils. Slow the transition to human pace.','Klaus sits on the works council. Every AI system must be discussed, documented, approved. Managed decline beats chaotic collapse.')),
node('THE MITTELSTAND QUESTION','Germany-specific: the industrial heart','The Hoffmann family has owned their precision optics firm for four generations. They employ 340 people in a town of 8,000. Their largest customer shifted 40% of orders to a Chinese AI competitor.',
    opt('MODERNIZATION FUND','\u20AC100B fund to help Mittelstand adopt AI while preserving character.','Subsidies flow. Some firms transform successfully. Others absorb funds without adapting. Results are uneven.'),
    opt('MANAGED CONSOLIDATION','Accept many firms cannot survive. Generous closure programs.','Towns lose anchor employers. Communities hollow out. But resources flow to firms that can compete.'),
    opt('PLATFORM COOPERATIVES','Help firms collectively build shared AI platforms. Cooperative ownership.','Competitors become collaborators. Some cooperatives thrive. Others collapse under governance complexity.'),
    opt('PROTECTED ZONES','Designate sectors where AI is limited. Human-made zones. Accept dual economy.','Heritage districts emerge. Human-made goods command premiums. Beautiful, valued, and economically marginal.')),
node('THE MEANING QUESTION','Arbeit and German identity','Arbeit means more than work in German. Post-war Germany rebuilt itself through honest labor. Now Petra M\u00FCller-Schmidt watches her children adapt to a gig economy with no life-purpose.',
    opt('REDEFINE CONTRIBUTION','National conversation redefining valuable contribution. Care, community, creativity as genuine Arbeit.','New categories emerge. The cultural shift is genuine but slow. Older Germans struggle; younger ones adapt.'),
    opt('EMBRACE M\u00DC\u00DFIGGANG','Rehabilitate productive leisure. Invest in arts, culture, recreation.','Cultural infrastructure expands. Those with education flourish. For factory workers, it feels like a euphemism.'),
    opt('VEREINE REVIVAL','Rebuild Germany\u2019s associational life. Sports clubs, choral societies, civic groups.','The Vereine modernize. Membership grows. Purpose emerges from belonging rather than production.'),
    opt('INDIVIDUAL RESPONSIBILITY','Meaning is personal. Provide material security and let people find their own purposes.','Some flourish. Others flounder. Inequality of wellbeing grows alongside material equality.')),
node('THE GOVERNANCE QUESTION','Co-determination in AI age','Mitbestimmung evolved when technology changed slowly. AI changes come in software updates. Some argue co-determination has become an obstacle to competitiveness.',
    opt('ALGORITHMIC CO-DETERMINATION','Extend worker council approval to AI deployment. Mandate algorithmic transparency.','Works councils gain AI specialists. Deployment slows but becomes more thoughtful.'),
    opt('REGULATORY GOVERNANCE','Federal regulation sets AI standards for all firms uniformly.','A level playing field emerges. But regulation moves slowly. Rules are outdated when written.'),
    opt('TRIPARTITE AI COUNCIL','National AI body: equal representation from business, labor, government.','The council becomes a deliberative space. Decisions are slow but carry legitimacy.'),
    opt('MARKET GOVERNANCE','Let markets drive AI adoption. Focus on compensation, not control.','AI adoption accelerates. Competitiveness improves. But workers lose voice in reshaping their lives.')),
node('THE EUROPEAN QUESTION','Germany-specific: sovereignty vs solidarity','The EU wants common AI regulation. Germany\u2019s fiscal capacity faces European demands. Some argue Germany must look inward; others say only European-scale action can work.',
    opt('DEEPER INTEGRATION','European-level AI policy. Common regulation, shared investment, pooled R&D.','European AI champions emerge. Decision-making slows. But the bloc achieves scale vs US and China.'),
    opt('FLEXIBLE COALITION','AI cooperation with willing partners. Multi-speed Europe.','Core nations move fast. The EU fragments. Smaller states feel abandoned.'),
    opt('NATIONAL PRIORITY','Focus resources on Germany\u2019s transition. Meet EU obligations but resist new commitments.','German resources concentrate domestically. European solidarity erodes.'),
    opt('CONDITIONAL SOLIDARITY','Support partners, but condition aid on reforms.','German influence persists. Partners resent conditions. Works economically, generates friction.')),
node('THE GLOBAL QUESTION','Between US tech and Chinese markets','Germany must choose between the American technology ecosystem and Chinese markets that buy German goods.',
    opt('TRANSATLANTIC ALIGNMENT','Align with US-led technology order. Accept dependency on American AI.','German firms gain cutting-edge AI. But dependency grows.'),
    opt('STRATEGIC AUTONOMY','Build European AI capability. Neither American nor Chinese.','European AI lags in scale but leads in trustworthiness.'),
    opt('BALANCED ENGAGEMENT','Maintain ties with both sides. Thread the needle.','Germany walks a tightrope. Both sides demand more commitment.'),
    opt('TECHNOLOGY BRIDGE','Position Germany as bridge between AI blocs.','Germany becomes a convener. Bridge-builders are trusted by neither side completely.')),
node('THE INEQUALITY QUESTION','Fracturing social solidarity','AI wealth concentrates while the Mittelstand middle class erodes. Germany\u2019s social market economy promise is breaking.',
    opt('WEALTH TAX + AUTOMATION LEVY','Aggressive redistribution. Tax AI profits heavily.','Revenues surge. Universal services expand. Some capital relocates.'),
    opt('CITIZEN WEALTH FUND','National investment fund with citizen dividends.','The fund grows. Dividends supplement income. Governance becomes politically charged.'),
    opt('EXPAND CO-DETERMINATION','Give workers ownership stakes in AI-deploying firms.','Worker ownership grows. The distinction between capital and labor blurs.'),
    opt('BASIC SERVICES','Free housing, transport, healthcare, education. Decouple living standards from income.','Universal services expand. Quality is adequate but uniform.')),
node('THE IDENTITY QUESTION','What does it mean to be German?','16% of Germany is foreign-born. Old identity markers \u2014 work, industry, achievement \u2014 dissolve. What holds a diverse post-industrial society together?',
    opt('CONSTITUTIONAL PATRIOTISM','Verfassungspatriotismus \u2014 identity through democratic values.','Civic education expands. It works intellectually but some find it emotionally thin.'),
    opt('CULTURAL INTEGRATION','German language, customs, values as integrating force.','Integration deepens. But the line between integration and assimilation blurs.'),
    opt('EUROPEAN IDENTITY','Being European as the primary identity.','European identity grows among the young. Older generations feel undermined.'),
    opt('PLURAL BELONGING','Multiple identities coexisting. German and Turkish, Bavarian and European.','Identity becomes fluid. The center holds but loosely.')),
node('THE GENERATIONAL QUESTION','Germany-specific: what the builders owe','The Wirtschaftswunder generation shaped a system for a world that no longer exists. What do they owe those who must live in its transformation?',
    opt('INTERGENERATIONAL COMPACT','Explicit agreement: older generations fund transition through higher taxes.','A formal compact emerges. Resentment exists on both sides, but so does shared sacrifice.'),
    opt('YOUTH INVESTMENT','Massive investment in under-35s. Training, housing, startup capital.','Resources flow to the young. Older Germans feel abandoned.'),
    opt('SHARED SACRIFICE','Everyone contributes equally regardless of age.','Formally fair but substantively unequal. Accumulated wealth advantages persist.'),
    opt('INSTITUTIONAL PRESERVATION','Protect institutions that worked. Adapt gradually.','Familiar systems continue. Some prove durable. Others prove outdated.')),
],
'australia': [
node('THE COMPENSATION QUESTION','The thin safety net meets AI','Dave Kowalski, a former mining technician from the Pilbara, discovers Australia\u2019s welfare system wasn\u2019t built for permanent displacement. JobSeeker is among the lowest benefits in the developed world.',
    opt('STRENGTHEN SAFETY NET','Dramatically increase JobSeeker generosity and accessibility.','Benefits rise to liveable levels. But means-testing bureaucracy grows. Dave spends weeks proving he deserves support.'),
    opt('UNIVERSAL BASIC INCOME','Every Australian adult receives a basic income. Fund through mining royalties and tech levies.','The UBI debate splits the nation. When it passes, Dave receives his payment with dignity intact.'),
    opt('SKILLS GUARANTEE','Lifetime learning entitlement. Free education at any age, with income support.','Dave enrolls in renewable energy management. The skills guarantee gives him a path. Whether the destination exists is another question.'),
    opt('MINIMAL INTERVENTION','Let markets adjust. Australia\u2019s adaptive economy will find equilibrium.','The market adjusts brutally. Those with assets survive. Regional towns empty.')),
node('THE RESOURCES QUESTION','Australia-specific: beyond minerals','Mining is already heavily automated. Rio Tinto\u2019s Pilbara operations run autonomous trucks, trains, and drills. When your role was being willing to work in harsh conditions, what happens when machines don\u2019t mind the heat?',
    opt('SOVEREIGN WEALTH FUND','Build a Norwegian-style fund from remaining resource wealth.','The fund grows but the moment has partly passed. What accumulates provides a buffer.'),
    opt('GREEN TRANSITION','Redirect mining expertise to renewable energy and critical minerals.','Australia becomes a renewable energy superpower. The skills transfer partially. But jobs are fewer.'),
    opt('VALUE-ADDING ONSHORE','Process minerals domestically. Build AI hardware supply chain.','Processing plants emerge. Value capture improves. But competing with Asia requires sustained subsidy.'),
    opt('MANAGED WIND-DOWN','Accept that the resources boom is ending. Plan orderly transition.','Towns given transition support fare better. But managed wind-down is cold comfort.')),
node('THE MEANING QUESTION','Beyond the fair go','Australia\u2019s identity was built on egalitarian mateship, sport, and outdoor lifestyle. Mia Chen-Williams wonders: without careers, what fills the void?',
    opt('SPORT AND COMMUNITY','Invest in community sport, outdoor recreation, civic institutions.','Sporting clubs become community anchors. Participation soars. For many, this is enough.'),
    opt('INDIGENOUS WISDOM','Look to First Nations concepts of connection to Country for alternative frameworks.','Indigenous-led programs gain traction. Caring for Country resonates. A genuine cultural exchange begins.'),
    opt('CREATIVE NATION','Invest in arts, culture, creativity. Australia as cultural producer.','The creative economy grows. Australian creativity finds global audiences. But cities benefit more.'),
    opt('PRAGMATIC ADAPTATION','Australians will figure it out. Trust individual resourcefulness.','The she\u2019ll be right approach works for many. Those without social networks struggle.')),
node('THE GOVERNANCE QUESTION','Regulating what we didn\u2019t build','Australia imports almost all its AI. It has limited technical expertise to assess what it\u2019s deploying.',
    opt('NATIONAL AI AUTHORITY','Establish a powerful federal regulator with teeth.','The authority gains international credibility. But struggles to keep pace with technology.'),
    opt('HARMONIZE WITH ALLIES','Adopt AI standards from trusted partners \u2014 EU, UK, US.','Alignment reduces costs. But imported values don\u2019t always fit Australian conditions.'),
    opt('LIGHT TOUCH','Minimal regulation. Let industry innovate. Intervene only when harm demonstrated.','Innovation accelerates. But harms accumulate before regulation catches up.'),
    opt('COMMUNITY-LEVEL GOVERNANCE','Empower states and communities to set AI rules.','Eight different regimes emerge. The patchwork creates confusion but also experimentation.')),
node('THE STRATEGIC QUESTION','Australia-specific: between great powers','AUKUS committed Australia to the American side. But China remains the largest trading partner. AI sharpens every edge.',
    opt('DEEPEN US ALLIANCE','Full alignment with American AI ecosystem.','American AI powers Australian government and industry. When American interests diverge, there\u2019s no alternative.'),
    opt('STRATEGIC HEDGING','Maintain both relationships. Thread the needle.','Australia walks the tightrope. Each crisis forces choices that erode the hedge.'),
    opt('MIDDLE POWER COALITION','Build AI governance coalition with Canada, Japan, Korea, Singapore.','The coalition gains influence through collective weight. But enforcement is limited.'),
    opt('DIGITAL SOVEREIGNTY','Build independent AI capability. Australian-controlled systems.','Critical systems run on Australian AI. Everything else remains dependent.')),
node('THE PACIFIC QUESTION','Australia-specific: regional responsibility','Australia is responsible for a region facing existential climate threat. Pacific nations need AI but risk becoming laboratories for unregulated technology.',
    opt('PACIFIC AI PARTNERSHIP','Co-develop AI solutions with Pacific nations. Genuine partnership.','Partnership programs launch. Progress is slow but relationships deepen.'),
    opt('SECURITY UMBRELLA','Extend Australia\u2019s AI security framework to the Pacific.','The umbrella provides protection but also dependency.'),
    opt('COMPETE WITH CHINA','Counter Chinese AI infrastructure offers with Australian alternatives.','Both sides compete. Pacific nations play both, extracting concessions.'),
    opt('PACIFIC AUTONOMY','Support Pacific nations in developing their own AI governance.','Capacity building takes years. But sovereignty is respected.')),
node('THE INEQUALITY QUESTION','Housing, wealth, and generations','Australia\u2019s wealth is concentrated in housing. The intergenerational divide is the sharpest in the developed world.',
    opt('HOUSING-LED REDISTRIBUTION','Comprehensive housing reform. Cap investment properties. Build social housing.','Housing becomes more affordable. Property owners protest. But the next generation can afford to live.'),
    opt('AI DIVIDEND','Tax AI productivity gains and distribute as universal dividend.','The dividend provides a floor. But doesn\u2019t address housing wealth gap.'),
    opt('SUPERANNUATION REFORM','Redirect the $4T super pool toward productive AI transition investment.','The pool becomes a transition tool. But retirement security erodes for those who draw down.'),
    opt('MARKET SOLUTIONS','Growth from AI will lift all boats.','The pie grows. But the slices grow more unequal.')),
node('THE IDENTITY QUESTION','Multicultural success meets AI','30% of Australia is foreign-born. But immigration\u2019s economic logic assumed labor scarcity. What happens to cohesion when jobs disappear?',
    opt('DEEPEN MULTICULTURALISM','Double down on diversity as strength.','Multicultural programs expand. Without economic integration, social integration strains.'),
    opt('INDIGENOUS RECONCILIATION','Use AI transition to address the foundational relationship. Treaty, truth, justice.','A historic moment. The disruption creates unexpected common ground.'),
    opt('CIVIC NATIONALISM','Australian values \u2014 fair go, egalitarianism \u2014 as unifying identity.','Civic identity programs launch. A common culture provides some cohesion.'),
    opt('REGIONAL IDENTITIES','Let Australia fragment into regional communities.','The regions diverge. Less a nation than a collection of places sharing a continent.')),
node('THE IMMIGRATION QUESTION','Australia-specific: who comes, who stays','Immigration built modern Australia. But AI displacement means the jobs that justified immigration may not exist.',
    opt('MAINTAIN HIGH IMMIGRATION','Continue bringing people regardless of labor market.','Cultural dynamism continues. Competition for diminishing work creates friction.'),
    opt('SHIFT TO AI-COMPLEMENTARY','Redesign immigration for AI era. Prioritize complementary skills.','New criteria are harder to define. But the intention shapes a different intake.'),
    opt('REDUCE SIGNIFICANTLY','Cut immigration as traditional employment shrinks.','The population stabilizes. Economy loses dynamism.'),
    opt('OPEN BORDERS','Radical openness. Let AI abundance fund universal inclusion.','A bold experiment. Some outcomes are beautiful. Others are chaotic.')),
],
'us': [
node('THE COMPENSATION QUESTION','Thinnest safety net meets AI','Marcus Williams worked at the Cleveland logistics center for 18 years. Third generation to lose a good job to technology. Unemployment insurance covers 26 weeks at 45%. His healthcare died with his job.',
    opt('EXPAND EXISTING SYSTEMS','Strengthen unemployment insurance, expand Medicaid. Patch the existing model.','Benefits extend to 52 weeks. Better but still temporary. Marcus cycles through retraining for jobs that may not exist.'),
    opt('UNIVERSAL BASIC INCOME','$1,200/month for every adult. Break the link between work and survival.','The political fight is brutal. When UBI passes, Marcus\u2019s material security stabilizes. Cleveland\u2019s social infrastructure has no replacement.'),
    opt('FEDERAL JOBS GUARANTEE','Government as employer of last resort. Infrastructure, care, environmental restoration.','Marcus gets a federal conservation job. The work is real but politically contested each election.'),
    opt('LET MARKETS ADJUST','America\u2019s traditional approach. Those who adapt prosper.','Marcus falls fast. No healthcare, diminishing savings, a resume full of obsolete skills.')),
node('THE FEDERAL QUESTION','US-specific: fifty states, fifty approaches','Colorado experiments. California regulates aggressively. Texas deregulates completely. Federal government is gridlocked.',
    opt('FEDERAL FRAMEWORK','National AI standards overriding state variation.','The legislation takes years. When it passes, it\u2019s already outdated. But rights are uniform.'),
    opt('STATE LABORATORIES','Let states experiment. Learn from variation.','Some states thrive. Others become regulatory deserts. Americans migrate toward protection.'),
    opt('REGIONAL COMPACTS','Groups of states coordinate. Western AI Compact, Great Lakes Agreement.','Compacts emerge naturally. But the gaps between them are significant.'),
    opt('CORPORATE SOVEREIGNTY','Accept that AI is governed from Silicon Valley, not Washington.','Platforms set rules. Democratic governance of AI becomes a polite fiction.')),
node('THE MEANING QUESTION','The American Dream without work','Reverend Diane Patterson watches her Atlanta congregation fracture as jobs disappear. America\u2019s work ethic runs deeper than economics \u2014 it\u2019s moral, even religious.',
    opt('REDEFINE THE DREAM','Expand the American Dream beyond economic achievement.','Reverend Patterson leads community rebuilding. Volunteering becomes a path to status.'),
    opt('ACHIEVE THROUGH TECHNOLOGY','AI as tool for individual achievement. Everyone an entrepreneur.','Some flourish with AI tools. Others lack skills or temperament. A new achievement gap opens.'),
    opt('FAITH AND COMMUNITY','Religious and civic institutions as meaning infrastructure.','Faith communities grow. Purpose through belonging and service. Secular Americans feel excluded.'),
    opt('CONSUMPTION AND ENTERTAINMENT','Consumer culture adapts. AI-produced goods and entertainment fill the void.','Entertainment becomes extraordinary. Some call it paradise. Others recognize the anesthesia.')),
node('THE CONTROL QUESTION','US-specific: governing what America built','Priya Sharma, AI safety researcher in San Francisco, knows her company\u2019s systems are becoming more capable than anyone predicted. Can humans govern smarter machines?',
    opt('PRECAUTIONARY REGULATION','Slow development until governance catches up.','Development slows in the US. Accelerates elsewhere. No catastrophic failures occur on American soil.'),
    opt('RACE TO THE FRONTIER','Maintain American AI leadership at all costs.','American AI leads the world. But the governance gap widens. Safety concerns are overridden.'),
    opt('PUBLIC AI','Develop AI as public utility. Government-funded, open-source, accountable.','A national AI lab emerges. Progress slower but democratic.'),
    opt('INDUSTRY PARTNERSHIP','Government and tech companies co-govern AI development.','In practice, industry captures regulation. The fox designed the henhouse.')),
node('THE CHINA QUESTION','US-specific: competition or coexistence','America and China are the only two AI superpowers. The competition shapes everything. But shared challenges require cooperation.',
    opt('COMPETE AND WIN','Full mobilization. Outspend, outinnovate China.','The race accelerates. Innovation is impressive. Competition crowds out cooperation on shared threats.'),
    opt('MANAGED COMPETITION','Compete on capability. Cooperate on safety.','Channels open for AI safety dialogue. Both sides cheat at margins. Outright conflict is avoided.'),
    opt('TECHNOLOGY DECOUPLING','Complete separation of AI ecosystems.','The split is costly. Innovation slows. The world chooses sides.'),
    opt('SHARED GOVERNANCE','Joint AI governance with China. Neither side governs alone.','The proposal is revolutionary. Domestic opposition fierce. But ungoverned superintelligence forces partnerships.')),
node('THE GLOBAL LEADERSHIP QUESTION','US-specific: the hegemon\u2019s choice','America built the post-war international order. Now AI is reshaping it. Should America maintain, transform, or abandon its global role?',
    opt('MAINTAIN LEADERSHIP','Update international institutions for AI. America leads global transition.','American leadership persists but the burden is enormous.'),
    opt('AMERICA FIRST','Withdraw from international commitments. Focus on domestic transition.','The international system fragments. Smaller nations are vulnerable.'),
    opt('SHARED LEADERSHIP','Distribute global responsibilities. A concert of AI powers.','Other nations step up. The transition from hegemony is messy.'),
    opt('NEW INSTITUTIONS','Build AI-era international organizations from scratch.','New institutions emerge alongside old ones. Redundancy but better fit.')),
node('THE INEQUALITY QUESTION','Most unequal developed economy','America was already the most unequal. AI amplifies everything. Tech billionaire wealth exceeds the GDP of most nations.',
    opt('NEW NEW DEAL','Comprehensive redistribution. Wealth taxes, universal services, profit-sharing.','The political battle is epoch-defining. Inequality begins to compress.'),
    opt('STAKEHOLDER CAPITALISM','Reform corporate governance. Workers on boards, profit-sharing.','Some corporations transform. Results are uneven but the principle gains ground.'),
    opt('OPPORTUNITY ZONES','Invest in left-behind communities. Place-based redistribution.','Some regions transform. Others absorb investment without changing.'),
    opt('TRUST THE MARKET','AI will create abundance. Growth lifts all boats.','Abundance arrives for some. The boats at the top rise; those at the bottom take on water.')),
node('THE IDENTITY QUESTION','What holds a fractured nation together?','More diverse, more divided, more uncertain than since the Civil War. Without work as shared experience, what holds 345 million people together?',
    opt('CIVIC RENEWAL','Invest in democratic participation, civic education, national service.','Civic programs expand. National service creates cross-cultural bonds.'),
    opt('CULTURAL PLURALISM','Celebrate difference. America as a mosaic, not melting pot.','Diverse communities thrive. But without shared experience, the mosaic becomes fragments.'),
    opt('PATRIOTIC IDENTITY','Rally around flag, Constitution, shared history.','Patriotic symbols gain power. But whose version of history?'),
    opt('POST-NATIONAL IDENTITY','Identity through global community, not nation.','Cosmopolitan identity appeals to the educated. Those rooted in place feel abandoned.')),
node('THE DEMOCRACY QUESTION','US-specific: can self-governance survive?','AI disinformation is indistinguishable from reality. Algorithmic manipulation shapes opinion at scale. Some argue democracy was designed for a world that is ending.',
    opt('DEMOCRATIC AI','Regulate AI in politics. Ban deepfakes, protect elections.','Regulations slow the tide. Democracy survives, battered.'),
    opt('AI-ENHANCED DEMOCRACY','Use AI to improve participation. Deliberative platforms, informed voting.','New democratic tools emerge. The digitally disconnected are further marginalized.'),
    opt('TECHNOCRATIC GOVERNANCE','Accept some decisions are too complex for voters. Expert bodies decide.','Efficiency improves. But accountability erodes. Citizens feel governed rather than governing.'),
    opt('DEMOCRATIC RESILIENCE','Trust institutions to adapt as they always have.','Institutions bend but mostly don\u2019t break. The variation is the system working.')),
],
'china': [
node('THE COMPENSATION QUESTION','1.38 billion in transition','Wei Xiaoming is 52, a migrant factory worker in Dongguan. His hukou registers him in rural Henan. His factory is automating. He has no local welfare rights, no pension access.',
    opt('UNIVERSAL SOCIAL INSURANCE','Extend coverage to all regardless of hukou. Universal healthcare, pensions.','The hukou system cracks. Migrant workers gain rights. Local governments resist.'),
    opt('AI DIVIDEND','Tax AI companies and distribute through digital wallets.','Digital payments arrive via WeChat. Easy to implement. But amounts are modest and the Party retains the off switch.'),
    opt('STATE EMPLOYMENT','Government as employer. Public works, environmental restoration.','Wei joins a river restoration project. The work is real but supervised and tracked.'),
    opt('MARKET TRANSITION','Let the private sector adjust. Accept transitional pain.','Some entrepreneurs thrive in Shenzhen. In Dongguan, factories close. The coastal-interior gap becomes a chasm.')),
node('THE PARTY QUESTION','China-specific: the CCP in the AI age','Secretary Chen manages a county in Henan. His performance metrics are all declining. AI offers tools of extraordinary power \u2014 for control and efficiency.',
    opt('AI-ENHANCED PARTY','Use AI to make Party governance more responsive and efficient.','Government services improve. But surveillance deepens. Citizens are managed, not represented.'),
    opt('CONTROLLED LIBERALIZATION','Gradually expand civil participation. Consultative governance.','Consultation platforms launch. Some input is incorporated. But the Party retains final authority.'),
    opt('MAINTAIN CONTROL','Tighten Party authority. AI transition is too dangerous for experimentation.','The social credit system becomes the AI-transition management tool. Order is maintained on the surface.'),
    opt('GRASSROOTS GOVERNANCE','Empower local experiments. Innovation from below.','Some experiments produce remarkable results. Others produce chaos. The center watches nervously.')),
node('THE MEANING QUESTION','From iron rice bowl to what?','Liu Yifan is 28. He lies flat \u2014 tangping \u2014 refusing the grind. The Chinese Dream of prosperity through struggle feels hollow when AI outperforms any human struggle.',
    opt('NATIONAL REJUVENATION','Purpose through China\u2019s rise. Contributing to the great rejuvenation.','Patriotic education intensifies. Liu finds nationalism hollow when his prospects are dim.'),
    opt('CULTURAL REVIVAL','Invest in traditional culture \u2014 calligraphy, philosophy, martial arts.','Cultural programs expand. Some find meaning. Others see another top-down campaign.'),
    opt('COMMUNITY RECONSTRUCTION','Rebuild community institutions hollowed by rapid urbanization.','Community centers emerge. Social connections rebuild. But in rural areas, communities have dispersed.'),
    opt('INDIVIDUAL FREEDOM','Less state direction, more personal space.','Liu starts making music. The Party watches this freedom nervously.')),
node('THE CONTROL QUESTION','China-specific: governing AI development','Dr. Zhang Lingling leads an AI research team in Shanghai. China\u2019s AI systems approach capabilities that challenge human oversight.',
    opt('PARTY CONTROL OF AI','AI development under direct Party supervision.','Development slows but remains controlled. Politicization drives top talent abroad.'),
    opt('TECHNOCRATIC OVERSIGHT','Expert bodies govern AI. Scientists make technical decisions.','Quality improves. But technocrats develop their own interests. A new elite emerges.'),
    opt('MARKET WITH GUARDRAILS','Let companies compete. Set safety standards. Enforce through inspection.','Innovation accelerates. Some cut corners. When things go wrong, consequences are severe.'),
    opt('OPEN DEVELOPMENT','Open-source AI. Transparency and distributed control.','A radical departure. The Party loses some control. Distributed development proves more resilient.')),
node('THE AMERICA QUESTION','China-specific: the other superpower','Technology restrictions forced parallel development. Chinese AI proved more capable than sanctions predicted. What relationship to seek?',
    opt('STRATEGIC COMPETITION','Outcompete America. National mobilization. Win the race.','Resources pour into AI. The risk of conflict grows alongside capability.'),
    opt('MANAGED COEXISTENCE','Compete in business, cooperate on safety.','Communication channels open. Both sides cheat at margins. But conflict is avoided.'),
    opt('SELF-RELIANCE','Complete technological independence.','Semiconductor independence proves costly but achievable. Innovation is isolated.'),
    opt('TECHNOLOGY BRIDGE','Position China as connector between AI ecosystems.','Belt and Road becomes AI Road. Chinese systems spread through developing world.')),
node('THE GLOBAL POSITION QUESTION','China-specific: superpower responsibilities','China\u2019s AI systems are deployed across Belt and Road nations. Global leadership requires trust \u2014 and trust requires transparency the Party resists.',
    opt('GLOBAL AI LEADERSHIP','Set international standards. Offer the Chinese model as alternative.','Chinese standards spread. Some welcome alternatives to American tech hegemony.'),
    opt('REGIONAL HEGEMONY','Focus on Asia-Pacific. China\u2019s sphere, China\u2019s rules.','Regional dominance consolidates. More ordered but less free.'),
    opt('SELECTIVE ENGAGEMENT','Participate when it serves Chinese interests. Abstain otherwise.','China picks and chooses. The international system becomes transactional.'),
    opt('SHARED GOVERNANCE','Genuine multilateralism. Accept constraints on sovereignty.','Surprising offer. Some genuine cooperation emerges. The Party struggles with constraints.')),
node('THE INEQUALITY QUESTION','Coastal elite vs interior majority','Grandma Zhou Meilan, 71, lives in rural Anhui. The AI economy concentrates in coastal cities. Rural China \u2014 500 million people \u2014 risks permanent exclusion.',
    opt('REDISTRIBUTE AGGRESSIVELY','Transfer AI wealth from coast to interior. Common prosperity enforced.','Transfers begin. Coastal elites resist. Policy is real but enforcement uneven.'),
    opt('DEVELOP THE INTERIOR','Bring AI industries inland. New tech hubs.','Interior cities attract investment. But talent prefers Shanghai and Shenzhen.'),
    opt('HUKOU REFORM','Abolish hukou. Let people move freely.','Cities swell. Rural areas empty. Chaotic but equalizing.'),
    opt('DUAL TRACK','Accept coastal and interior China develop differently.','Two Chinas crystallize. One joins the global AI economy. The other lives differently.')),
node('THE IDENTITY QUESTION','What does it mean to be Chinese?','Amina Tursun, 29, Uyghur in Urumqi. China\u2019s AI transition raises identity questions that are political dynamite.',
    opt('UNIFIED CHINESE IDENTITY','One China, one identity. Han culture as national culture.','Mandarin dominates. Minority cultures are preserved in museums. Amina\u2019s distinctiveness fades.'),
    opt('MULTICULTURAL CHINA','Fifty-six ethnicities, one nation. Real autonomy for minorities.','Autonomy expands in practice. Minority languages thrive. The Party watches devolution nervously.'),
    opt('CIVILIZATION STATE','China as civilization, not nation-state. Five thousand years of continuity.','Civilizational identity provides depth. But whose civilization? The construction is selective.'),
    opt('INDIVIDUAL IDENTITY','Chinese citizens define their own identities. Less collective, more personal.','Young Chinese embrace individuality. The Party views individualism as a Western import.')),
node('THE GOVERNANCE QUESTION','China-specific: how should China be governed?','This is the question beneath all others. China\u2019s governance model was designed for rapid development. AI transition requires something different.',
    opt('REFORMED PARTY STATE','The Party adapts. More responsive, consultative, technically capable.','The Party evolves. Citizens are better served. But they remain subjects, not citizens.'),
    opt('DEMOCRATIC OPENING','Begin genuine democratization. Local elections, independent judiciary.','Elections begin at village level. The process is messy. Freedom is unpredictable.'),
    opt('TECHNO-AUTHORITARIANISM','Full surveillance state. AI manages everything.','Efficiency is extraordinary. Freedom disappears. Citizens live in a gilded cage.'),
    opt('FEDERATED CHINA','Genuine autonomy for provinces. Real devolution.','Power disperses. Some regions flourish; others struggle. China becomes several countries.')),
],
}

OUTCOMES = [
    {'id':'silverEquilibrium','name':'THE SILVER EQUILIBRIUM','tier':'hopeful','desc':'A managed transition to shared prosperity. Work changes; dignity persists. Technology serves human ends.'},
    {'id':'gardenSociety','name':'THE GARDEN SOCIETY','tier':'hopeful','desc':'A society that chose restraint. AI handles drudgery; humans handle meaning. Slower growth, deeper connection.'},
    {'id':'contributionSociety','name':'THE CONTRIBUTION SOCIETY','tier':'hopeful','desc':'Purpose through giving. Work redefined as contribution \u2014 care, creativity, community, stewardship.'},
    {'id':'commonsRenaissance','name':'THE COMMONS RENAISSANCE','tier':'hopeful','desc':'AI as shared resource. Cooperative ownership, open-source systems, community governance.'},
    {'id':'managedPlateau','name':'THE MANAGED PLATEAU','tier':'mixed','desc':'Competent technocratic management maintains stability without inspiration. Things work. They just don\u2019t sing.'},
    {'id':'generationalBargain','name':'THE GENERATIONAL BARGAIN','tier':'mixed','desc':'An explicit deal between generations. Those who built the old world fund those who must build the new one.'},
    {'id':'meaningCrisis','name':'THE MEANING CRISIS','tier':'troubled','desc':'Material needs met. Purpose is not. Prosperity without meaning is its own kind of poverty.'},
    {'id':'dualEconomy','name':'THE DUAL ECONOMY','tier':'troubled','desc':'Two societies in one country. Those connected to AI wealth live in abundance. Those disconnected decline.'},
    {'id':'newGildedAge','name':'THE NEW GILDED AGE','tier':'troubled','desc':'AI wealth concentrates in fewer hands than any previous technology. Democracy becomes polite fiction.'},
    {'id':'surveillanceState','name':'THE SURVEILLANCE STATE','tier':'troubled','desc':'Order through observation. AI monitors, predicts, controls. Safety guaranteed; freedom is the price.'},
    {'id':'controlledDecline','name':'CONTROLLED DECLINE','tier':'troubled','desc':'Multiple failures compound. Not collapse \u2014 something slower, sadder. A society diminishing by degree.'},
]

BASE_SCORES = {
    'japan':{'silverEquilibrium':15,'gardenSociety':12,'managedPlateau':14,'meaningCrisis':12,'generationalBargain':13,'contributionSociety':8,'surveillanceState':6,'controlledDecline':4,'newGildedAge':5,'dualEconomy':4,'commonsRenaissance':3},
    'germany':{'managedPlateau':16,'silverEquilibrium':15,'gardenSociety':13,'commonsRenaissance':12,'generationalBargain':12,'contributionSociety':10,'meaningCrisis':9,'dualEconomy':5,'newGildedAge':4,'surveillanceState':3,'controlledDecline':3},
    'australia':{'silverEquilibrium':16,'managedPlateau':15,'gardenSociety':10,'commonsRenaissance':8,'generationalBargain':6,'contributionSociety':5,'newGildedAge':4,'dualEconomy':3,'controlledDecline':3,'meaningCrisis':2,'surveillanceState':0},
    'us':{'newGildedAge':14,'managedPlateau':10,'meaningCrisis':10,'silverEquilibrium':8,'generationalBargain':8,'dualEconomy':7,'contributionSociety':6,'commonsRenaissance':5,'surveillanceState':4,'gardenSociety':3,'controlledDecline':3},
    'china':{'surveillanceState':18,'managedPlateau':16,'controlledDecline':14,'newGildedAge':13,'dualEconomy':10,'meaningCrisis':10,'silverEquilibrium':8,'generationalBargain':8,'contributionSociety':6,'commonsRenaissance':3,'gardenSociety':2},
}

# Weights: country -> list of 9 nodes, each node is list of 4 dicts (A,B,C,D)
WEIGHTS = {
'japan':[[{'silverEquilibrium':8,'meaningCrisis':6,'commonsRenaissance':4},{'managedPlateau':8,'generationalBargain':8,'contributionSociety':3},{'newGildedAge':12,'dualEconomy':10,'meaningCrisis':4},{'contributionSociety':12,'silverEquilibrium':6,'gardenSociety':4}],[{'meaningCrisis':8,'managedPlateau':4,'surveillanceState':4},{'silverEquilibrium':10,'generationalBargain':6},{'gardenSociety':12,'contributionSociety':6},{'gardenSociety':8,'contributionSociety':8,'commonsRenaissance':4}],[{'contributionSociety':12,'silverEquilibrium':6},{'meaningCrisis':10,'dualEconomy':4},{'silverEquilibrium':10,'gardenSociety':8,'commonsRenaissance':4},{'gardenSociety':6,'silverEquilibrium':4}],[{'commonsRenaissance':8,'silverEquilibrium':4,'gardenSociety':4},{'newGildedAge':10,'dualEconomy':6},{'managedPlateau':12,'surveillanceState':8},{'commonsRenaissance':12,'contributionSociety':6}],[{'commonsRenaissance':6,'contributionSociety':4},{'silverEquilibrium':8,'managedPlateau':6},{'dualEconomy':8,'newGildedAge':4},{'gardenSociety':10,'controlledDecline':6}],[{'commonsRenaissance':8,'silverEquilibrium':4},{'managedPlateau':6,'silverEquilibrium':4},{'surveillanceState':6,'newGildedAge':4},{'commonsRenaissance':10,'contributionSociety':4}],[{'silverEquilibrium':10,'commonsRenaissance':8},{'silverEquilibrium':8,'generationalBargain':8},{'newGildedAge':14,'dualEconomy':10},{'commonsRenaissance':12,'contributionSociety':8}],[{'commonsRenaissance':8,'contributionSociety':6},{'gardenSociety':8,'controlledDecline':4},{'contributionSociety':10,'silverEquilibrium':6},{'meaningCrisis':6,'dualEconomy':4}],[{'gardenSociety':4,'controlledDecline':4},{'managedPlateau':6,'silverEquilibrium':4},{'silverEquilibrium':8,'gardenSociety':6},{'meaningCrisis':4,'managedPlateau':4}]],
'germany':[[{'managedPlateau':10,'generationalBargain':8},{'silverEquilibrium':8,'meaningCrisis':6},{'contributionSociety':10,'managedPlateau':6},{'gardenSociety':10,'commonsRenaissance':4}],[{'managedPlateau':10,'silverEquilibrium':8},{'dualEconomy':12,'newGildedAge':8},{'commonsRenaissance':14,'contributionSociety':8},{'gardenSociety':12,'dualEconomy':6}],[{'contributionSociety':12,'silverEquilibrium':6},{'meaningCrisis':8},{'silverEquilibrium':10,'commonsRenaissance':6},{'meaningCrisis':6,'dualEconomy':4}],[{'gardenSociety':8,'managedPlateau':6},{'managedPlateau':8,'silverEquilibrium':4},{'managedPlateau':10,'commonsRenaissance':6},{'newGildedAge':8,'dualEconomy':6}],[{'commonsRenaissance':8,'managedPlateau':6},{'dualEconomy':6,'managedPlateau':4},{'gardenSociety':6,'controlledDecline':4},{'managedPlateau':6,'silverEquilibrium':4}],[{'managedPlateau':6,'silverEquilibrium':4},{'silverEquilibrium':6,'managedPlateau':4},{'managedPlateau':8},{'commonsRenaissance':6,'contributionSociety':4}],[{'silverEquilibrium':10,'commonsRenaissance':8},{'silverEquilibrium':8,'generationalBargain':8},{'commonsRenaissance':10,'contributionSociety':6},{'gardenSociety':6,'managedPlateau':4}],[{'commonsRenaissance':6,'contributionSociety':4},{'gardenSociety':6,'managedPlateau':4},{'commonsRenaissance':4,'silverEquilibrium':4},{'meaningCrisis':4}],[{'generationalBargain':10,'silverEquilibrium':6},{'contributionSociety':8,'silverEquilibrium':4},{'managedPlateau':6,'gardenSociety':4},{'managedPlateau':8,'gardenSociety':6}]],
'australia':[[{'managedPlateau':10,'silverEquilibrium':6},{'gardenSociety':8,'commonsRenaissance':6},{'contributionSociety':8,'silverEquilibrium':6},{'newGildedAge':10,'dualEconomy':8}],[{'silverEquilibrium':10,'managedPlateau':6},{'gardenSociety':8,'contributionSociety':6},{'managedPlateau':8,'silverEquilibrium':4},{'controlledDecline':6,'managedPlateau':4}],[{'silverEquilibrium':8,'gardenSociety':6},{'commonsRenaissance':8,'contributionSociety':6},{'contributionSociety':8,'commonsRenaissance':4},{'meaningCrisis':4,'managedPlateau':4}],[{'managedPlateau':10,'silverEquilibrium':6},{'managedPlateau':8,'silverEquilibrium':4},{'newGildedAge':6,'dualEconomy':4},{'commonsRenaissance':8,'gardenSociety':4}],[{'managedPlateau':8,'silverEquilibrium':4},{'managedPlateau':6,'silverEquilibrium':6},{'managedPlateau':6,'commonsRenaissance':4},{'gardenSociety':6,'commonsRenaissance':4}],[{'commonsRenaissance':8,'contributionSociety':6},{'managedPlateau':6,'silverEquilibrium':4},{'managedPlateau':4,'dualEconomy':4},{'commonsRenaissance':6,'gardenSociety':4}],[{'silverEquilibrium':10,'commonsRenaissance':8},{'silverEquilibrium':8,'generationalBargain':6},{'generationalBargain':6,'managedPlateau':4},{'newGildedAge':10,'dualEconomy':8}],[{'commonsRenaissance':6,'silverEquilibrium':4},{'commonsRenaissance':8,'gardenSociety':6},{'managedPlateau':6,'silverEquilibrium':4},{'dualEconomy':6,'meaningCrisis':4}],[{'managedPlateau':6,'dualEconomy':4},{'silverEquilibrium':6,'managedPlateau':4},{'gardenSociety':6,'managedPlateau':4},{'commonsRenaissance':6,'meaningCrisis':4}]],
'us':[[{'managedPlateau':8,'generationalBargain':6},{'silverEquilibrium':8,'commonsRenaissance':4},{'contributionSociety':10,'managedPlateau':6},{'newGildedAge':12,'dualEconomy':10}],[{'managedPlateau':10,'silverEquilibrium':6},{'dualEconomy':6,'commonsRenaissance':4},{'managedPlateau':6,'commonsRenaissance':6},{'newGildedAge':8,'surveillanceState':4}],[{'contributionSociety':10,'silverEquilibrium':6},{'meaningCrisis':6,'newGildedAge':4},{'gardenSociety':6,'commonsRenaissance':4},{'meaningCrisis':8,'dualEconomy':4}],[{'gardenSociety':6,'commonsRenaissance':6},{'newGildedAge':8,'managedPlateau':4},{'commonsRenaissance':10,'contributionSociety':6},{'managedPlateau':8,'newGildedAge':4}],[{'managedPlateau':6,'newGildedAge':4},{'silverEquilibrium':6,'managedPlateau':4},{'controlledDecline':6,'dualEconomy':4},{'commonsRenaissance':8,'silverEquilibrium':4}],[{'managedPlateau':8,'silverEquilibrium':4},{'controlledDecline':4,'dualEconomy':4},{'commonsRenaissance':6,'silverEquilibrium':4},{'commonsRenaissance':4,'managedPlateau':4}],[{'silverEquilibrium':12,'commonsRenaissance':8},{'contributionSociety':8,'silverEquilibrium':6},{'managedPlateau':6,'dualEconomy':4},{'newGildedAge':14,'dualEconomy':10}],[{'commonsRenaissance':8,'contributionSociety':6},{'dualEconomy':4,'meaningCrisis':2},{'managedPlateau':4,'surveillanceState':2},{'meaningCrisis':4,'commonsRenaissance':2}],[{'commonsRenaissance':6,'gardenSociety':4},{'commonsRenaissance':4,'contributionSociety':4},{'surveillanceState':6,'managedPlateau':4},{'managedPlateau':6,'silverEquilibrium':4}]],
'china':[[{'silverEquilibrium':12,'commonsRenaissance':6},{'generationalBargain':10,'managedPlateau':8},{'contributionSociety':10,'surveillanceState':6},{'newGildedAge':12,'dualEconomy':10}],[{'surveillanceState':10,'managedPlateau':8},{'managedPlateau':8,'silverEquilibrium':4},{'surveillanceState':12,'controlledDecline':6},{'commonsRenaissance':8,'gardenSociety':4}],[{'managedPlateau':6,'surveillanceState':4},{'gardenSociety':6,'silverEquilibrium':4},{'silverEquilibrium':8,'commonsRenaissance':6},{'meaningCrisis':6,'commonsRenaissance':4}],[{'surveillanceState':8,'managedPlateau':6},{'managedPlateau':10,'silverEquilibrium':4},{'newGildedAge':8,'managedPlateau':4},{'commonsRenaissance':10,'gardenSociety':4}],[{'controlledDecline':4,'newGildedAge':4},{'silverEquilibrium':6,'managedPlateau':4},{'controlledDecline':6,'managedPlateau':4},{'dualEconomy':6,'newGildedAge':4}],[{'surveillanceState':6,'managedPlateau':4},{'managedPlateau':6,'controlledDecline':4},{'managedPlateau':6,'newGildedAge':4},{'commonsRenaissance':6,'silverEquilibrium':4}],[{'silverEquilibrium':10,'commonsRenaissance':6},{'managedPlateau':6,'silverEquilibrium':4},{'dualEconomy':8,'controlledDecline':4},{'dualEconomy':10,'newGildedAge':8}],[{'surveillanceState':6,'managedPlateau':4},{'commonsRenaissance':6,'silverEquilibrium':4},{'gardenSociety':4,'silverEquilibrium':4},{'meaningCrisis':4,'commonsRenaissance':2}],[{'managedPlateau':8,'surveillanceState':4},{'meaningCrisis':4,'commonsRenaissance':6},{'surveillanceState':12,'controlledDecline':6},{'commonsRenaissance':8,'gardenSociety':4}]],
}

# ═══════════════════════════════════════
# BUILD SPREADSHEET
# ═══════════════════════════════════════

wb = openpyxl.Workbook()
hf = Font(name='Arial',bold=True,size=10,color='FFFFFF')
hfill = PatternFill('solid',fgColor='1a1a2e')
cf = Font(name='Arial',size=10)
wa = Alignment(wrap_text=True,vertical='top')
tb = Border(bottom=Side(style='thin',color='e0e0e0'))

def sh(ws,cols):
    for i,c in enumerate(cols,1):
        cell=ws.cell(row=1,column=i,value=c);cell.font=hf;cell.fill=hfill;cell.alignment=Alignment(horizontal='center',vertical='center')
    ws.row_dimensions[1].height=24;ws.freeze_panes='A2'

def ar(ws,r,vals):
    for i,v in enumerate(vals,1):
        cell=ws.cell(row=r,column=i,value=v);cell.font=cf;cell.alignment=wa;cell.border=tb

# README
ws=wb.active;ws.title='README'
ws.sheet_properties.tabColor='2dd4bf'
readme=[('AI TRANSITION EXPLORER \u2014 CONTENT MANAGEMENT',''),('',''),('SHEET GUIDE',''),('Countries','Config: IDs, names, labels, population, employment, coordinates'),('Themes','One-line taglines per country per era'),('Briefings','Context briefing narratives'),('Nodes','Decision node metadata: title, subtitle, situation'),('Options','All A/B/C/D options: label, description, consequence'),('Outcomes','The 11 possible endpoints'),('Base Scores','Starting affinity per country \u00D7 outcome'),('Weights','Score adjustments per choice'),('',''),('WORKFLOW',''),('1. Edit text in this spreadsheet',''),('2. Run: python xlsx_to_json.py content.xlsx journey-data.json',''),('3. Run: python json_to_module.py journey-data.json journey-data.js',''),('4. App imports journey-data.js \u2014 no code changes for text edits',''),('',''),('CONTENT IDS',''),('Format: {cc}_{era}_n{node}_{option}',''),('Example: jp_2036_n1_A = Japan 2036 Node 1 Option A','')]
for i,(a,b) in enumerate(readme,1):
    c1=ws.cell(row=i,column=1,value=a);c2=ws.cell(row=i,column=2,value=b)
    if i in[1,3,13,19]:c1.font=Font(name='Arial',bold=True,size=12)
    elif b:c1.font=Font(name='Arial',bold=True,size=10,color='2dd4bf');c2.font=Font(name='Arial',size=10,color='666666')
    else:c1.font=Font(name='Arial',size=10)
ws.column_dimensions['A'].width=55;ws.column_dimensions['B'].width=65

# Countries
w=wb.create_sheet('Countries');sh(w,['country_id','name','label','pop_2036','employment_2036','lat','lng'])
for i,(cid,d) in enumerate(COUNTRIES.items(),2):ar(w,i,[cid,d['name'],d['label'],d['pop2036'],d['employment2036'],d['lat'],d['lng']])
for i,x in enumerate([14,18,8,10,14,6,6],1):w.column_dimensions[get_column_letter(i)].width=x

# Themes
w=wb.create_sheet('Themes');sh(w,['country_id','era','theme']);r=2
for cid,eras in THEMES.items():
    for era,th in eras.items():ar(w,r,[cid,era,th]);r+=1
w.column_dimensions['A'].width=14;w.column_dimensions['B'].width=8;w.column_dimensions['C'].width=50

# Briefings
w=wb.create_sheet('Briefings');sh(w,['country_id','era','briefing_text']);r=2
for cid,txt in BRIEFINGS.items():ar(w,r,[cid,2036,txt]);w.row_dimensions[r].height=80;r+=1
w.column_dimensions['A'].width=14;w.column_dimensions['B'].width=8;w.column_dimensions['C'].width=90

# Nodes
w=wb.create_sheet('Nodes');sh(w,['content_id','country_id','era','node_index','title','subtitle','situation'])
prefixes={'japan':'jp','germany':'de','australia':'au','us':'us','china':'cn'}
r=2
for cid,nodes in NODES.items():
    for ni,n in enumerate(nodes):
        ar(w,r,[f'{prefixes[cid]}_2036_n{ni+1}',cid,2036,ni+1,n['title'],n['sub'],n['situation']])
        w.row_dimensions[r].height=45;r+=1
w.column_dimensions['A'].width=14;w.column_dimensions['B'].width=12;w.column_dimensions['C'].width=6;w.column_dimensions['D'].width=8;w.column_dimensions['E'].width=32;w.column_dimensions['F'].width=38;w.column_dimensions['G'].width=85

# Options
w=wb.create_sheet('Options');sh(w,['content_id','country_id','era','node_index','option','label','description','consequence'])
r=2
for cid,nodes in NODES.items():
    for ni,n in enumerate(nodes):
        for opt_letter in 'ABCD':
            o=n['options'][opt_letter]
            ar(w,r,[f'{prefixes[cid]}_2036_n{ni+1}_{opt_letter}',cid,2036,ni+1,opt_letter,o['label'],o['description'],o['consequence']])
            r+=1
w.column_dimensions['A'].width=16;w.column_dimensions['B'].width=12;w.column_dimensions['C'].width=6;w.column_dimensions['D'].width=8;w.column_dimensions['E'].width=6;w.column_dimensions['F'].width=32;w.column_dimensions['G'].width=65;w.column_dimensions['H'].width=65

# Outcomes
w=wb.create_sheet('Outcomes');sh(w,['outcome_id','name','tier','description'])
for i,o in enumerate(OUTCOMES,2):ar(w,i,[o['id'],o['name'],o['tier'],o['desc']])
w.column_dimensions['A'].width=22;w.column_dimensions['B'].width=28;w.column_dimensions['C'].width=10;w.column_dimensions['D'].width=85

# Base Scores
w=wb.create_sheet('Base Scores');oids=[o['id'] for o in OUTCOMES];sh(w,['country_id']+oids)
for i,(cid,sc) in enumerate(BASE_SCORES.items(),2):ar(w,i,[cid]+[sc.get(oid,0) for oid in oids])
w.column_dimensions['A'].width=14
for c in range(2,13):w.column_dimensions[get_column_letter(c)].width=16

# Weights
w=wb.create_sheet('Weights');sh(w,['country_id','node_index','option','outcome_id','weight'])
r=2
for cid,nodes_w in WEIGHTS.items():
    for ni,node_opts in enumerate(nodes_w):
        for oi,opt_w in enumerate(node_opts):
            for oid,wt in opt_w.items():
                ar(w,r,[cid,ni+1,'ABCD'[oi],oid,wt]);r+=1
w.column_dimensions['A'].width=14;w.column_dimensions['B'].width=10;w.column_dimensions['C'].width=8;w.column_dimensions['D'].width=22;w.column_dimensions['E'].width=8

xlsx_path='ai-transition-content.xlsx'
wb.save(xlsx_path)
print(f"Spreadsheet: {xlsx_path}")

# ═══════════════════════════════════════
# BUILD JSON
# ═══════════════════════════════════════
data = {
    'countries': COUNTRIES,
    'themes': {k:{str(ek):ev for ek,ev in v.items()} for k,v in THEMES.items()},
    'briefings': {k:{'2036':v} for k,v in BRIEFINGS.items()},
    'nodes': {},
    'outcomes': OUTCOMES,
    'baseScores': BASE_SCORES,
    'weights': WEIGHTS,
}
for cid,nodes in NODES.items():
    data['nodes'][cid] = {'2036': nodes}

json_path='journey-data.json'
with open(json_path,'w',encoding='utf-8') as f:
    json.dump(data,f,ensure_ascii=False,indent=2)
print(f"JSON: {json_path}")

# ═══════════════════════════════════════
# BUILD JS MODULE
# ═══════════════════════════════════════
js_path='journey-data.js'
with open(js_path,'w',encoding='utf-8') as f:
    f.write('// AI Transition Explorer — Content Data Module\n')
    f.write('// Auto-generated from spreadsheet. Edit the .xlsx, not this file.\n\n')
    f.write(f'const DATA = {json.dumps(data, ensure_ascii=False)};\n\n')
    f.write('export default DATA;\n')
print(f"JS Module: {js_path}")

# Stats
nn=sum(len(v) for v in NODES.values())
no=nn*4
nw=sum(sum(sum(len(ow) for ow in nw) for nw in cw) for cw in WEIGHTS.values())
print(f"\nContent: {len(COUNTRIES)} countries, {nn} nodes, {no} options, {len(OUTCOMES)} outcomes, {nw} weight entries")
