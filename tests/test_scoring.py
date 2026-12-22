from sitesense.scoring import build_report
def test_report_has_score_and_categories():
    p={"url":"https://example.com/","status":200,"title":"Example company home page","meta_description":"A useful description.","h1_count":1,"images_total":1,"images_missing_alt":0,"empty_links":0,"unlabeled_inputs":0,"viewport":True,"canonical":True,"word_count":200}
    r=build_report([p])
    assert 0<=r["overall_score"]<=100
    assert "SEO" in r["categories"]
