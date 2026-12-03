# 선행연구의 용어와 기존 기호로 정리한 THAIE 모형

2026-12-03. Opus의 검토를 반영해 기존 기호와 설명 문장을 최종 정리했다. 수식·기호·계산값·F1.1의 실험 규칙은 바꾸지 않았다. 인용 번호는 문서 끝의 출처와 연결된다. 문헌에서 가져온 정의와 본 연구의 계산식을 구분한다.

## 1. LLM 노출 점수와 과업 수행시간

Eloundou 등의 LLM 노출 평가는 LLM 또는 LLM 기반 시스템에 접근할 수 있으면 같은 품질에서 인간의 과업 수행시간을 절반 이상 줄일 수 있는지를 판단한다[1]. 본 연구의 e_s는 그 평가를 한국어 과업 문장에 전이해 추정한 점수다. d_s는 Claude가 추정한 인간 단독 수행시간을 학습 라벨로 사용해 한국어 문장에 전이한 추정치이며[2], 한국 근로자의 실측 시간과는 구분한다.

METR는 인간 수행시간에 따른 성공확률의 로지스틱 곡선(logistic success curve)을 적합한다[3,10]. 기존 원고의 “완료곡선”은 이 곡선을 가리킨다. 한국어 직장 과업에서 직접 관찰한 성공확률은 아니다. h_m은 그 곡선이 .5가 되는 인간 수행시간이고 κ_m은 로그 수행시간에 대한 기울기다. 기존 제출본의 기호를 유지한다.

\[
e_s\in[0,1],\qquad d_s>0,\qquad
p_m(d)=\sigma\!\left[\kappa_m(\log_2h_m-\log_2d)\right].
\]

\[
\lambda_s(m)=e_sp_m(d_s),\qquad
a_s(m)=e_s\{1-p_m(d_s)\},\qquad
\lambda_s(m)+a_s(m)=e_s.
\]

\[
E_j=\frac1{|S_j|}\sum_{s\in S_j}e_s,\qquad
X_o=\frac1{|J_o|}\sum_{j\in J_o}E_j,
\]

\[
\Lambda_o(m)=\frac1{|J_o|}\sum_{j\in J_o}\frac1{|S_j|}
\sum_{s\in S_j}\lambda_s(m),\qquad
\rho_o(m)=\frac{\Lambda_o(m)}{X_o}\quad(X_o>0).
\]

\(h_m=h_{50,m}\)이며

\[
\kappa_m=\frac{\ln4}{\log_2(h_m/h_{80,m})}.
\]

λ_s(m)=e_s p_m(d_s)는 본 연구가 정의한 THAIE다. 위 인용은 입력 개념의 출처이며, 곱셈식 자체가 선행연구에서 검증됐다는 뜻은 아니다. 한국 과업에 대입한 p_m(d_s)는 METR 곡선에서 계산한 가중치로 사용한다. a_s는 e_s에서 λ_s를 뺀 값이며 실제 지원 효과나 노동의 보완성을 측정한 것으로 해석하지 않는다. a_s는 새로 도입한 양이 아니다. 실제 투고 원고 main.tex의 식 split(103행)에 이미 있으며, 106행도 대수적 분해라고 명시한다. 기존 수식의 일관성을 위해 보존하되 이번 후보 비교에 별도의 결과 변수로 추가하지 않는다.

직업 집계는 먼저 사전 항목 안의 문장을 평균하고, 그다음 직업에 속한 항목을 평균한다. ρ_o는 두 직업 점수의 비율이며 실제로 성공한 과업의 비율이 아니다. 50%·80% 지평으로 κ_m을 복원하는 식은 모델별 곡선에 해당한다.

## 2. 공통 기울기 로지스틱 모형

\[
\kappa_m=\kappa\quad\text{for all }m,
\qquad
p_m(d)=\sigma\!\left[\kappa\log_2(h_m/d)\right].
\]

공통 기울기 로지스틱 모형(shared-slope logistic model)은 여러 모델의 기울기를 같게 두고 위치는 모델마다 다르게 추정한다[4,5]. 이는 기존 모형에서 κ_m=κ라는 제약을 두는 것이다. 구현에 절편이 필요하면

\[
\alpha_m^{\mathrm{cap}}=\kappa\log_2h_m,\quad
\operatorname{logit}p_m(d)=\alpha_m^{\mathrm{cap}}-\kappa\log_2d
\]

로 쓴다. h와κ는 같은 적합에서 추정한다. 공통 기울기라는 이름이 모든 영역·모든 미래 모델에서 같은 기울기가 성립한다는 뜻은 아니다.

## 3. 시점별 공개 모델 곡선의 최댓값

\[
\mathcal M_t=\{m:\text{공개일}_m\le\text{월말 }t\},\qquad
p_\star(d;t)=\max_{m\in\mathcal M_t}p_m(d).
\]

METR의 frontier models라는 용어는 출처가 있다[3]. 다만 아래 점별 최댓값은 본 연구의 계산 규칙이며 METR가 이 결합식을 검증했다는 뜻은 아니다. 각 월말까지 공개된 모델들의 완료곡선을 비교하고, 주어진 수행시간에서 가장 큰 값을 택한다. p_★는 이 점별 최댓값(pointwise maximum)을 나타내는 본 연구의 표기다. 공통 기울기에서는

\[
h_\star(t)=\max_{m\in\mathcal M_t}h_m,\qquad
p_\star(d;t)=\sigma\!\left[\kappa\log_2\{h_\star(t)/d\}\right].
\]

\[
\lambda_s(t)=e_sp_\star(d_s;t),\qquad
\Lambda_o(t)=\sum_{s\in o}\omega_{so}\lambda_s(t),\qquad
X_o=\sum_{s\in o}\omega_{so}e_s.
\]

\(\omega_{so}=1/(|J_o||S_j|)\)로 기존 집계 규칙을 보존한다. 이 가중치는 사전 항목과 문장 수에 따르며, 근로자가 각 과업에 쓰는 시간 비중과 다르다[6]. 실제 기업이 모델을 선택하거나 도입한 정도를 나타내는 값도 아니다. 곡선의 모양이 모델마다 다르면 수행시간에 따라 최댓값을 주는 모델이 달라질 수 있어, 전체 경로가 단일 모델을 뜻하지 않는다. 공개 모델 자료가 없는 달은 NA로 둔다. 기준 변화량은

\[
\Delta\Lambda_o^{\mathrm{Mar23}}(t)
=\Lambda_o(t)-\Lambda_o(2023\text{-}03),\quad t\ge2023\text{-}03
\]

를 보조 사양으로 유지한다.

## 4. 평균 로그 수행시간과 수식 전개에 쓰는 값

기존 제출본·홈페이지의 직업 로그 수행시간은 그대로

\[
\boxed{L_o=\sum_{s\in o}\omega_{so}\ln d_s}
\]

로 둔다. \(\exp L_o\)는 같은 가중치의 기하평균 시간이다.

다음 M_o는 X_o>0일 때 “직업 노출 점수 X_o × (노출 점수로 가중한 평균 log₂ 수행시간 − μ)”로 설명할 수 있다. 여기서 평균의 정규화 가중치는 ω_so e_s / X_o다. X_o=0이면 이 가중평균은 정의되지 않지만 원래 합계식의 M_o는 0이다. Taylor 전개를 간단히 쓰기 위한 보조 계산값이며, 별도의 새로운 현상이나 이미 정립된 노출 개념의 이름을 붙이지 않는다.

\[
\boxed{
M_o=\sum_{s\in o}\omega_{so}e_s(\log_2d_s-\mu),
\qquad
\mu=\frac1{39102}\sum_{s\in\mathrm{all}}\log_2d_s
}
\]

로 쓴다. μ는 직업 연결에서 탈락한 문장도 포함한 원래 39,102개 문장 전체의 log₂ 수행시간을 동일 가중으로 평균한 값이다. 따라서 2^μ는 그 문장 집합의 추정 수행시간의 기하평균이다. 직업별 집계 가중치로 계산한 exp L_o와 구분한다. 이전 F1의 L은 이 M을 뜻했다. 두 개념의 정확한 관계는

\[
M_o=X_o\left(\frac{L_o}{\ln2}-\mu\right)
+\operatorname{Cov}_{\omega,o}(e_s,\log_2d_s).
\]

L_o와 M_o는 같은 값이 아니다. L_o는 기존 논문의 평균 로그 수행시간으로 보존하고, 이전 F1에서 L이라고 쓴 보조 계산값만 M으로 구분한다. 이 관계식은 본 연구 수식의 대수적 전개이며 선행연구의 새로운 경험적 결과처럼 인용하지 않는다.

## 5. 회귀 잔차와 점수의 비율

\[
\mathbf D_X=[\mathbf1,\mathbf X],\qquad
\mathbf Q_X=\mathbf I-\mathbf D_X\mathbf D_X^+,
\]

\[
\boxed{\mathbf R(t)=\mathbf Q_X\boldsymbol\Lambda(t)},\qquad
\widetilde{\mathbf M}=\mathbf Q_X\mathbf M.
\]

각 월에 직업별 THAIE를 기존 노출 점수 X_o와 상수항에 선형 회귀한다. 회귀 잔차(regression residual)는 관측값과 적합값의 차이다[7]. Q_X는 이 잔차를 계산하는 행렬이다. 설계행렬D_X와 직업 점수X_o를 구분한다. 현재 R은 162개 직업에 동일 가중치를 적용한 월별 횡단면 회귀의 잔차다.

Frisch–Waugh–Lovell 정리는 같은 표본·가중치·통제변수를 사용해 종속변수와 관심 설명변수를 각각 잔차화하면 원래 다중회귀의 관심 계수를 얻는다는 결과다[9]. 따라서 월별 상수항과 X_o×월만으로 Λ를 잔차화하고 표본과 가중치도 같을 때 위 R과 대응한다. 실제 고용 회귀에 직업 고정효과나 추가 통제가 있거나 표본·가중치가 다르면 전체 설계에 맞춰 다시 잔차화해야 한다. R 자체는 고용의 잔차도 인과효과도 아니다.

\(R_o(t)\)는 위 회귀의 잔차이고 \(\rho_o(t)=\Lambda_o(t)/X_o\)는 점수의 비율이다. 둘은 다른 양이다. \(X_o=0\)에서는ρ가 미정의지만R은 정의된다. R에는 선형 적합으로 설명되지 않은 모든 차이가 남는다. 이를 순수한 시간지평 효과나 인과효과라고 부르지 않는다.

## 6. Taylor 근사와 특이값 분해

\[
g(t)=\sigma[\kappa\{\log_2h_\star(t)-\mu\}],\qquad
\widetilde g(t)=\kappa g(t)\{1-g(t)\}.
\]

\[
\Lambda_o(t)=X_og(t)-M_o\widetilde g(t)+q_o(t),
\]

\[
\boxed{
\mathbf R(t)=-\widetilde g(t)\widetilde{\mathbf M}
+\mathbf Q_X\mathbf q(t).
}
\]

\(q_o(t)\)는 1차 Taylor 전개에서 남는 항이다. 대안 모형의 성공확률 상한은 \(q_{\max}\)로 구분한다. 정확한 Λ와R을 먼저 계산하고 위 근사는 그 관계를 설명하는 데 사용한다.

잔차 행렬에는 특이값 분해(singular value decomposition, SVD)를 적용한다. 첫 번째 성분을 사용하면 행렬을 하나의 직업별 벡터와 하나의 월별 벡터의 곱으로 근사할 수 있다. 이는 표준적인 순위1 행렬 근사(rank-one approximation)다[8].

\[
\mathbf R_* =\mathbf U\boldsymbol\Sigma\mathbf V^\top,
\qquad
r_o=U_{o1},\quad s(t)=\Sigma_{11}V_{t1},
\qquad R_o(t)\approx r_os(t).
\]

r_o는 첫 번째 좌특이벡터의 직업별 값이고, s(t)는 첫 번째 우특이벡터에 첫 번째 특이값을 곱한 월별 값이다. 부호는 corr(r,−M~)>0으로 정한다. 첫 성분이 설명하는 행렬 제곱합의 비율과 상관은 자료에서 계산하며 특정 수치를 가정하지 않는다. 이 분해만으로 AI의 독립적인 기술충격이나 노동시장 메커니즘을 식별했다고 쓰지 않는다.

M~은 μ의 상수 이동에 불변이지만 g와 전체 문장 수행시간의 기하평균은 그렇지 않다. g~는 이 기하평균 시간에서 log2 d에 대한 완료곡선의 음의 미분값이며, 월별 기술 발전속도나 기업 확산속도가 아니다.

## 7. 비교할 시점의 정의

\[
A(t)=\operatorname{SD}_oR_o(t),\quad
T_A=\arg\max_tA(t),
\]

\[
T_B=\inf\{t:p_\star(2^\mu;t)\ge0.5\},\qquad
T_C=\arg\max_t\widetilde g(t).
\]

A(t)는 직업 간 회귀 잔차의 표준편차다. T_A는 그 값이 최대인 월이다. T_B는 전체 39,102개 문장의 추정 수행시간의 기하평균 2^μ에서 곡선값이 .5 이상이 된 첫 달이고, T_C는 관측 월에서 g~가 최대인 달이다. 이 세 계산에 별도의 경제 현상 이름을 붙이지 않는다.

동률·관측 경계·미도달을 보고한다. 계단 경로에서 B와 C는 다를 수 있다. 이 결과를 청년 고용에 대한 충격이나 확산의 정점으로 해석하지 않는다.

## 8. 후보별 표기와 새 고용 확장

후보를 구분할 때만 위첨자(c)를 붙인다. 후보 이름은 공통 기울기 로지스틱 모형[4,5], 공유 단조 spline 모형[5], 성공확률의 상한을 둔 로지스틱 모형[4], Weibull 생존함수 모형[4]을 쓴다. 특정 선행연구의 이름을 쓰더라도 우리 구현과 다른 설정은 명시한다. 함수형과 학습 규칙은 F1.1을 따르며 용어 정제로 후보나 성능을 변경하지 않는다.

새 고용 확장에서 F1의 L잔차×월,E×월은 이 통일안의 M잔차×월,X×월을 뜻한다. 원 논문의 평균 로그시간 L을 대신 넣으면 다른 실험이 된다. 표준화할 때는 기존 원고의 Z 표기를 사용하고 계수의 단위를 명시한다. 새 보조 계산값의 회귀계수를 기존 연구의 시간효과·난도효과라고 자동 해석하지 않는다.

수식의 동치는 이전 verify_notation.py와 NOTATION_EQUIVALENCE_QA.json에서 확인했다. 이번에는 설명 문장만 바꾸었으며 기존 원고·홈페이지·데이터·F1.1은 수정하지 않았다. 용어와 기호의 최종 정리본이다. 실험 후보의 우열은 아직 확정하지 않았다.


## 출처

[1] Eloundou et al. GPTs are GPTs, §3.3 및 rubric. https://arxiv.org/html/2303.10130v5

[2] Anthropic. Economic Index report: Economic primitives, 2026. https://www.anthropic.com/research/anthropic-economic-index-january-2026-report

[3] METR. Task-Completion Time Horizons of Frontier AI Models, 방법·FAQ. https://metr.org/time-horizons/

[4] Barry. Impact of modeling assumptions on time horizon results, 2026. https://metr.org/notes/2026-03-20-impact-of-modelling-assumptions-on-time-horizon-results/

[5] Nguyen and Fithian. On the estimation and validity of AI time horizons, 2026. https://arxiv.org/html/2610.12466v1

[6] Hatgis-Kessell et al. Estimating time spent on work tasks, 2026. https://arxiv.org/html/2608.05172v1

[7] NIST/SEMATECH e-Handbook, §4.4.4. https://itl.nist.gov/div898/handbook/pmd/section4/pmd44.htm

[8] Eckart and Young. The approximation of one matrix by another of lower rank, 1936. https://doi.org/10.1007/BF02288367

[9] Hansen. Econometrics, 2010 revision, §3.7 Residual Regression, Theorem 3.7.1. https://users.ssc.wisc.edu/~xshi28/Econometrics_Hansen.pdf (2026-12-03 접속 확인). 같은 통제변수에 대한 잔차 회귀의 계수 동치에 한해 인용한다.

각 인용의 적용 범위와 열람 기록은 TERMINOLOGY_AND_SOURCE_GUIDE_20261202.md에 정리했다. 이 문서의 THAIE 결합식·M·R의 구체적 구성은 본 연구의 정의이며, 인용된 문헌이 그 전체 모형을 검증했다는 뜻은 아니다.

[10] Kwa et al. (2025). Measuring AI Ability to Complete Long Software Tasks. NeurIPS 2025, arXiv:2503.14499. https://arxiv.org/abs/2503.14499 (2026-12-03 접속 확인, 현재 v4). 성공확률 곡선과 50% 과업 완료 시간지평의 출처이며 한국 직장 과업으로의 전이를 검증한 인용은 아니다.
