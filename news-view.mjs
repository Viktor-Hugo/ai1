export function toView(response) {
  if (response.status === 'ok') {
    return { items: response.titles, message: '' };
  }

  if (response.status === 'empty') {
    return { items: [], message: '검색 결과가 없습니다.' };
  }

  // 'error' 및 정의되지 않은 status는 동일한 수집 실패 메시지로 처리
  return { items: [], message: '뉴스 제목을 수집하지 못했습니다. 다시 시도해 주세요.' };
}
