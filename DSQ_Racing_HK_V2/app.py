
from pathlib import Path
import pandas as pd
import streamlit as st

BASE=Path(__file__).resolve().parent
st.set_page_config(page_title="DSQ Racing HK",page_icon="🏇",layout="wide")
st.markdown("""<style>
.stApp{background:#0B1220;color:#F8FAFC}
[data-testid="stSidebar"]{background:#101C30}
/* Explicit contrast for Streamlit sidebar and widget labels */
[data-testid="stSidebar"] *, [data-testid="stSidebar"] label,
[data-testid="stSidebar"] p, [data-testid="stSidebar"] span,
[data-testid="stSidebar"] [data-testid="stMarkdownContainer"]{color:#F1F5F9!important}
[data-testid="stSidebar"] [data-testid="stCaptionContainer"] p{color:#CBD5E1!important}
[data-testid="stSidebar"] [role="radiogroup"] label{color:#F1F5F9!important}
[data-testid="stSidebar"] [role="radiogroup"] label:has(input:checked){background:#1E3A42;border-radius:8px}
[data-testid="stSidebar"] [role="radiogroup"] label:has(input:checked) p{color:#6EE7B7!important;font-weight:700}
/* Widget headings must remain legible on the dark main canvas */
[data-testid="stWidgetLabel"] p, [data-testid="stWidgetLabel"] label,
[data-testid="stSelectbox"] label p, [data-testid="stRadio"] label p,
[data-testid="stMarkdownContainer"] p{color:#F1F5F9}
[data-testid="stCaptionContainer"] p{color:#CBD5E1!important}
/* Keep select controls dark and their text bright */
[data-baseweb="select"]>div{background:#172336!important;border-color:#475569!important;color:#F8FAFC!important}
[data-baseweb="select"] input,[data-baseweb="select"] span{color:#F8FAFC!important}
[data-baseweb="popover"] [role="listbox"]{background:#172336!important}
[data-baseweb="popover"] [role="option"]{color:#F8FAFC!important;background:#172336!important}
[data-baseweb="popover"] [role="option"]:hover{background:#254B49!important}
[data-testid="stMetricLabel"] p{color:#CBD5E1!important}

[data-testid="stMetric"]{background:#172336;border:1px solid #26374B;border-radius:14px;padding:15px}
[data-testid="stMetricValue"]{color:#34D399}
h1,h2,h3{color:#F8FAFC!important}
div[data-testid="stDataFrame"]{border:1px solid #26374B;border-radius:10px}
</style>""",unsafe_allow_html=True)

from profiles import JOCKEYS, TRAINERS
from season import JOCKEY_RESULTS, TRAINER_RESULTS
@st.cache_data
def load():
    data = pd.read_csv(BASE / "data" / "coverage.csv", dtype={"race_id": str})
    required = {"jockey", "trainer", "venue"}
    if not required.issubset(data.columns):
        raise ValueError(f"Missing CSV columns: {required - set(data.columns)}")
    return data
try:
    df = load()
except (OSError, ValueError) as exc:
    st.error(f"Cannot load historical archive: {exc}")
    st.stop()
def label(p): return f"{p[0]} · {p[1]}"
def portrait(folder,p,width=170):
    path = BASE / 'assets' / folder / p[2]
    if path.is_file():
        st.image(str(path), width=width)
    else:
        st.warning(f'Portrait unavailable: {p[2]}')
def summary(n,values,rounded=False):
    a,b=st.columns(2)
    a.metric('Total records · 場次',n)
    b.metric('Season first-place rate · 冠軍率' if rounded else 'Season victories · 冠軍', f'{values[0]}%' if rounded else values[0])
    rates=list(values) if rounded else [100*v/n for v in values]
    rates.append(100-sum(rates))
    st.subheader('全季成績 · Season results')
    st.table(pd.DataFrame({'Finishing position 名次':['1st 冠軍','2nd 亞軍','3rd 季軍','Others 其他'],'Percentage':[f'{v:.0f}%' if rounded else f'{v:.2f}%' for v in rates]}).set_index('Finishing position 名次'))
    st.caption('Others includes any unclassified results. '+('Source percentages are rounded to whole numbers.' if rounded else 'Percentages use all recorded starts.'))
st.sidebar.markdown('## DSQ :green[Racing] HK')
st.sidebar.caption('2025/26 · Historical sports archive')
page=st.sidebar.radio('Navigate',['騎師統計 · Jockey Statistics','練馬師統計 · Trainer Statistics','騎練配搭 · Jockey × Trainer'])
st.title(page)
if page.startswith('騎師'):
    j=st.selectbox('選擇騎師 · Jockey',JOCKEYS,format_func=label)
    a,b=st.columns([1,4])
    with a: portrait('jockeys',j)
    with b: st.header(label(j)); st.caption('2025/26 Season')
    summary(int((df.jockey==j[0]).sum()),JOCKEY_RESULTS[j[0]])
elif page.startswith('練馬'):
    t=st.selectbox('選擇練馬師 · Trainer',TRAINERS,format_func=label)
    a,b=st.columns([1,4])
    with a: portrait('trainers',t)
    with b: st.header(label(t)); st.caption('2025/26 Season')
    summary(t[3],TRAINER_RESULTS[t[0]],TRAINERS.index(t)>=5)
else:
    j=st.selectbox('選擇騎師 · Jockey',JOCKEYS,format_func=label)
    t=st.selectbox('選擇練馬師 · Trainer',TRAINERS,format_func=label)
    a,b,c=st.columns([1,1,3])
    with a: portrait('jockeys',j,140)
    with b: portrait('trainers',t,140)
    with c: st.header(f'{j[1]} × {t[1]}'); st.caption('2025/26 Season')
    sub=df[(df.jockey==j[0]) & (df.trainer==t[0])]
    st.metric('Historical shared rides 合作場次',len(sub))
    st.subheader('合作紀錄 · Partnership archive')
    st.table(pd.DataFrame({'Racecourse 馬場':['沙田 Sha Tin','跑馬地 Happy Valley'],'Historical rides':[int((sub.venue==v).sum()) for v in ['沙田','跑馬地']]}).set_index('Racecourse 馬場'))
st.caption('Independent historical sports archive · DSQ Racing HK V2.0')
