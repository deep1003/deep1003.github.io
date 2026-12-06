# OECD 회원국 확장 분석의 공개 재현자료

공개 집계만으로 그림을 다시 그리는 명령은 다음과 같다.

```sh
python render_extension.py --data . --output figures_reproduced
```

Python, pandas, numpy, matplotlib와 한국어 글꼴이 필요하다. 그림은 기존 23개국과 확장 38개국의 점추정·95.000% 구간을 비교한다. K01 사회보장, K02 보건, K03 고용, K04 돌봄, K05 교육, K06 주택을 사용하며 전기 빈 회색 마름모와 후기 채운 적색 원은 같은 y좌표다. 차이는 %p이며 비율 %와 다르다.

전체 문서별 분류·집계의 재현에는 적법하게 접근할 수 있는 원 입력과 동결 판정이 필요하다. 공개 자료에 원문·행 ID·모델의 문서별 응답은 포함하지 않는다. analyze_extension.py, validate_extension.py, independent_bootstrap.py는 해당 비공개 입력이 있는 연구 폴더 구조에서 실행하는 코드다. 독립 부트스트랩은 주 추정 코드의 희소행렬 곱과 다른 bincount 구현을 사용한다. 신규 LLM 추론을 두 번 반복한 검증이 아니다.

원자료와 CSV의 계산 정밀도는 유지하였다. 저자·서체·표시 형식 변경은 계산값을 바꾸지 않는다. 공식 코드북 원문은 CATEGORY_CODEBOOK_FINAL.json이며 공개 표시 별칭은 K02 보건이다.
