"""Shared assertions for evidence-first chat responses."""
def assert_answer(result, expected_issue=None):
    assert result['status']=='answered',result
    assert result['retrieval']['status']=='matched' and result['retrieval']['policy']=='answer_first'
    assert result['sources'] and result['steps']
    if expected_issue is not None:
        assert result['issue']==expected_issue,(expected_issue,result['issue'],result['normalized_query'])
    assert all(s['eligible'] and 0<=s['normalized_score']<=1 for s in result['sources'])
    assert all(s['crop']==result['crop'] and s['url'].startswith('https://') for s in result['sources'])
    assert all(step['source_id'] in {s['id'] for s in result['sources']} for step in result['steps'])
    assert 'similarity score' not in result['message'].lower()
