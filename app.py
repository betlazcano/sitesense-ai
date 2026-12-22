import json
import streamlit as st
from sitesense.crawler import crawl_site
from sitesense.scoring import build_report

st.set_page_config(page_title="SiteSense AI", page_icon="🔎", layout="wide")
st.title("🔎 SiteSense AI")
st.caption("Evidence-based website quality evaluator · SEO · Accessibility · Content · UX")
st.write("Analyze a public website and receive prioritized, page-specific recommendations.")
with st.form("audit"):
    url=st.text_input("Website URL",placeholder="https://example.com")
    limit=st.slider("Maximum pages",1,15,6)
    run=st.form_submit_button("Run website audit",type="primary")
if run:
    try:
        with st.spinner("Crawling and evaluating pages..."):
            st.session_state.report=build_report(crawl_site(url,limit))
    except Exception as e:
        st.error(str(e))
r=st.session_state.get("report")
if r:
    st.header(r["site"])
    a,b,c=st.columns(3)
    a.metric("Overall score",f'{r["overall_score"]}/100')
    b.metric("Pages analyzed",r["pages_analyzed"])
    c.metric("Findings",len(r["findings"]))
    cols=st.columns(len(r["categories"]))
    for col,(name,d) in zip(cols,r["categories"].items()): col.metric(name,f'{d["score"]}/100')
    st.subheader("Priority findings")
    for f in r["findings"]:
        with st.expander(f'{f["severity"]} · {f["title"]}'):
            st.caption(f["page"]); st.write(f["evidence"]); st.markdown("**Recommendation:** "+f["recommendation"])
    st.subheader("Page details")
    st.dataframe(r["pages"],use_container_width=True,hide_index=True)
    st.download_button("Download JSON",json.dumps(r,indent=2),"sitesense-report.json","application/json")
    csv="severity,title,page,evidence,recommendation\n"+"\n".join(",".join('"'+str(f[k]).replace('"','""')+'"' for k in ["severity","title","page","evidence","recommendation"]) for f in r["findings"])
    st.download_button("Download findings CSV",csv,"sitesense-findings.csv","text/csv")
    st.caption("Heuristic scores are diagnostic indicators, not guarantees of rankings, WCAG compliance, or user experience.")
