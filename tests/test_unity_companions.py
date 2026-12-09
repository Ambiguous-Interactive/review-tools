import base64
import json
import urllib.error

import pytest

from test_openai_review import review
from test_safety import setup_review


def change(old, new):
    return (f'diff --git a/{old} b/{new}\n--- a/{old}\n+++ b/{new}\n'
            '@@ -1 +1 @@\n-old\n+new\n')


@pytest.mark.parametrize(('companion', 'expected'), [('Blob', True), (None, False), ('Tree', None)])
def test_exact_head_companion_is_case_sensitive_and_blob_only(monkeypatch, companion, expected):
    path = 'Runtime/Renamed "Café".cs'
    def fetch(method, url, headers, body=None, raw=False):
        assert url == 'https://api.github.com/graphql'
        assert method == 'POST'
        assert body['variables']['head'] == 'a' * 40
        assert json.dumps('a' * 40 + ':' + path + '.meta') in body['query']
        assert not {'text', 'content', 'entries'}.intersection(body['query'].split())
        return {'data': {'repository': {'head': {'__typename': 'Commit'},
                                       'asset0': {'__typename': 'Blob'},
                                       'meta0': {'__typename': companion} if companion else None}}}
    monkeypatch.setattr(review, 'http_json', fetch)
    assert review.lookup_unity_companions('o/r', 'fake', 'a' * 40, [path]).get(path) is expected


@pytest.mark.parametrize(('asset', 'companion', 'wanted'), [
    ('Blob', 'Blob', False), ('Blob', None, True), (None, None, False),
    ('Blob', 'error', False), ('Blob', 'partial response', False),
])
def test_review_checks_single_purpose_absence_proposals_and_keeps_other_findings(monkeypatch, asset, companion, wanted):
    path = 'Assets/Scripts/Player.cs'
    keep = {'path': path, 'line': 1, 'severity': 'major', 'title': 'Missing import guard',
            'failure': 'Without the required .meta importer setting the saved data is lost.',
            'fix': 'Validate the importer setting before saving.'}
    response = {'output_text': json.dumps({'summary': 'Companion missing.', 'findings': [keep],
                                           'missing_unity_meta_for': [path, path, 'Assets/NotReviewed.cs']})}
    calls = setup_review(monkeypatch, change('Assets/Scripts/Previous.cs', path), response)
    original = review.http_json
    lookups = []
    def fetch(method, url, headers, body=None, raw=False):
        if url.endswith('/graphql'):
            lookups.append(body)
            if companion == 'error':
                raise urllib.error.URLError('quota')
            if companion == 'partial response':
                return {'errors': [{'message': 'unavailable'}], 'data': {'repository': {'meta0': None}}}
            return {'data': {'repository': {'head': {'__typename': 'Commit'},
                                           'asset0': {'__typename': asset} if asset else None,
                                           'meta0': {'__typename': companion} if companion else None}}}
        if '/contents/AGENTS.md?' in url:
            return {'type': 'file', 'encoding': 'base64', 'content': base64.b64encode(b'Unity package').decode()}
        return original(method, url, headers, body, raw)
    monkeypatch.setattr(review, 'http_json', fetch)
    assert review.main(['--pr', '1']) == 0
    assert len(lookups) == 1
    assert 'Previous.cs.meta' not in lookups[0]['query']
    request = next(b for _, url, b in calls if url == review.OPENAI_API)
    assert 'missing_unity_meta_for' in request['text']['format']['schema']['properties']
    posted = next(b for method, url, b in calls if method == 'POST' and url.endswith('/reviews'))
    assert 'Companion missing.' not in posted['body']
    assert posted['comments'][0]['body'].startswith('**major: Missing import guard**')
    assert len(posted['comments']) == 1 + wanted
    if companion == 'Blob':
        assert "anchor file's .meta companion is tracked" in posted['comments'][0]['body']
        assert json.dumps(path) + ': "present"' in request['input']
    if wanted:
        assert path + '.meta' in posted['comments'][1]['body']

def test_renames_deletions_and_exclusions_use_reviewed_postimages():
    renamed = ('diff --git "a/Assets/Old name.cs" "b/Assets/New name.cs"\n'
               'similarity index 100%\nrename from "Assets/Old name.cs"\nrename to "Assets/New name.cs"\n')
    deleted = change('Assets/Gone.cs', 'Assets/Gone.cs').replace('+++ b/Assets/Gone.cs', '+++ /dev/null')
    protected = renamed.replace('Assets/Old name.cs', 'Assets/Resources/private.cs')
    chunks, _, _ = review.plan_review(renamed + deleted + protected, 8000, 1)
    assert review.unity_asset_paths(chunks[0]) == ['Assets/New name.cs']
    assert 'private.cs' not in chunks[0]


def test_other_repositories_keep_original_contract(monkeypatch):
    calls = setup_review(monkeypatch, change('Tests/file.py', 'Tests/file.py'))
    assert review.main(['--pr', '1']) == 0
    assert all(not url.endswith('/graphql') for _, url, _ in calls)
    request = next(b for _, url, b in calls if url == review.OPENAI_API)
    assert 'missing_unity_meta_for' not in request['text']['format']['schema']['properties']


def test_unchecked_paths_cannot_gain_evidence_from_other_names(monkeypatch):
    seen = []
    def fetch(method, url, headers, body=None, raw=False):
        seen.append(body)
        return {'data': {'repository': {'head': {'__typename': 'Commit'},
                                       'asset0': {'__typename': 'Blob'}, 'meta0': None,
                                       'asset1': {'__typename': 'Blob'}, 'meta1': {'__typename': 'Blob'}}}}
    monkeypatch.setattr(review, 'http_json', fetch)
    paths = ['Runtime/A.cs', 'Runtime/a.cs', 'Runtime/Other/A.cs']
    facts = review.lookup_unity_companions('o/r', 't', 'a'*40, paths + [f'Assets/{i}.cs' for i in range(1000)])
    assert facts == {paths[0]: False, paths[1]: True}
    assert len(seen) == 1
    assert 'asset63:' in seen[0]['query'] and 'asset64:' not in seen[0]['query']
