export function toView(response) {
  if (response.status === 'ok') {
    return { items: response.titles, message: '' };
  }

  return { items: [], message: '검색 결과가 없습니다.' };
}
