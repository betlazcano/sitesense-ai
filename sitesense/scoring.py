from statistics import mean
def finding(sev,title,page,evidence,recommendation):
    return {"severity":sev,"title":title,"page":page,"evidence":evidence,"recommendation":recommendation}
def build_report(pages):
    findings=[]; buckets={"SEO":[],"Accessibility":[],"Content":[],"UX signals":[]}
    for p in pages:
        u=p["url"]; s=100
        if not p["title"]:
            s-=25; findings.append(finding("High","Missing page title",u,"No HTML title element found.","Add a unique, descriptive page title."))
        elif not 15<=len(p["title"])<=65:
            s-=10; findings.append(finding("Medium","Review title length",u,f'Title has {len(p["title"])} characters.',"Review it for clarity and concise search-result presentation."))
        if not p["meta_description"]:
            s-=20; findings.append(finding("Medium","Missing meta description",u,"No meta description found.","Add a page-specific summary."))
        if p["h1_count"]==0:
            s-=20; findings.append(finding("High","Missing H1 heading",u,"No H1 element found.","Add a clear primary heading."))
        elif p["h1_count"]>1:
            s-=8; findings.append(finding("Low","Multiple H1 headings",u,f'{p["h1_count"]} H1 elements found.',"Review the heading hierarchy."))
        if not p["canonical"]: s-=5
        buckets["SEO"].append(max(0,s))
        s=100
        if p["images_missing_alt"]:
            s-=min(35,p["images_missing_alt"]*5); findings.append(finding("High" if p["images_missing_alt"]>3 else "Medium","Images missing alt attributes",u,f'{p["images_missing_alt"]} of {p["images_total"]} images have no alt attribute.',"Add meaningful alt text to informative images; use empty alt for decorative images."))
        if p["unlabeled_inputs"]:
            s-=min(30,p["unlabeled_inputs"]*10); findings.append(finding("High","Form controls may lack labels",u,f'{p["unlabeled_inputs"]} controls appear unlabeled.',"Give every form control a visible label or accessible name."))
        buckets["Accessibility"].append(max(0,s))
        s=100
        if p["word_count"]<80:
            s-=25; findings.append(finding("Low","Very little page text",u,f'{p["word_count"]} words detected.',"Check whether the page provides enough context and useful information."))
        buckets["Content"].append(max(0,s))
        s=100
        if not p["viewport"]:
            s-=25; findings.append(finding("High","Missing mobile viewport",u,"No viewport meta tag found.","Add a responsive viewport declaration and test on mobile."))
        if p["empty_links"]:
            s-=min(25,p["empty_links"]*5); findings.append(finding("Medium","Links may have no accessible text",u,f'{p["empty_links"]} links lack text or image alt text.',"Give links descriptive text or an accessible label."))
        buckets["UX signals"].append(max(0,s))
    cats={k:{"score":round(mean(v))} for k,v in buckets.items()}
    findings.sort(key=lambda x:{"High":0,"Medium":1,"Low":2}[x["severity"]])
    return {"site":pages[0]["url"].split("/")[2],"overall_score":round(mean(x["score"] for x in cats.values())),
    "pages_analyzed":len(pages),"categories":cats,"findings":findings,
    "pages":[{"URL":p["url"],"HTTP status":p["status"],"Title":p["title"],"H1 count":p["h1_count"],"Has meta description":bool(p["meta_description"]),"Images missing alt":p["images_missing_alt"],"Words":p["word_count"]} for p in pages]}
