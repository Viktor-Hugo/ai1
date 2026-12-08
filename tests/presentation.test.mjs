import test from 'node:test';
import assert from 'node:assert/strict';
import { toView } from '../news-view.mjs';

test('preserves the order of a successful result', () => {
  assert.deepEqual(toView({ status: 'ok', titles: ['첫 제목', '둘째 제목'] }), {
    items: ['첫 제목', '둘째 제목'], message: '',
  });
});

test('displays a successful search with no results', () => {
  assert.deepEqual(toView({ status: 'empty', titles: [] }), {
    items: [], message: '검색 결과가 없습니다.',
  });
});

test('reports collection failure separately from a successful empty search', () => {
  assert.deepEqual(toView({ status: 'error', titles: [] }), {
    items: [], message: '뉴스 제목을 수집하지 못했습니다. 다시 시도해 주세요.',
  });
});
