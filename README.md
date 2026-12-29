# Reading Reactions as Sentences

**Buchwald–Hartwig C–N 결합 반응의 수율 예측과 메커니즘 검증**  
양성준 · 서울대학교 화학생물공학부 · 2026년 「화학생물공학을 위한 인공지능」 기말 프로젝트

[보고서 열기](report.pdf) · [코드와 실행 결과 보기](yield_prediction.ipynb) · [실행 방법](#run)

**수율을 잘 예측하는 모델은 반응의 어느 단계가 느린지도 알아낼 수 있을까?**

아릴 할라이드를 모델의 어느 단계에 입력하는지 바꿔 보았다. 미학습 첨가제에 대한 평균 R²는 **0.678에서 0.673**으로 거의 달라지지 않았다. 반면 할로젠에 따라 점수가 크게 달라지는 단계는 산화적 첨가에서 탈양성자화로 옮겨갔다. 이 실험에서 최종 수율만으로 실제 속도 결정 단계를 식별하기는 어려웠다.

![아릴 아이오다이드와 클로라이드의 평균 로그 점수 차이가 원래 모델에서는 산화적 첨가에, 대조 모델에서는 탈양성자화에 집중된다.](halogen_effect.png)

*막대는 각 모델 안에서 아릴 아이오다이드와 클로라이드의 평균 로그 점수 차이를 나타낸다. FullCV_01의 학습 부분으로 모델을 학습한 뒤 학습 반응을 포함한 전체 시트에서 계산했다. 이 점수는 모델이 수율을 설명하기 위해 학습한 상대값이다. 실제 속도상수는 측정하지 않았다.*

## 실험 설계

Ahneman 등의 고속 대량 실험(HTE) 데이터 **3,955건**을 사용했다. 리간드 4종, 첨가제 22종, 염기 3종, 아릴 할라이드 15종이 달라지고 아민은 p-toluidine으로 고정된다.

1. **분자 표현** — 문장 속 단어처럼 각 성분이 맡은 역할을 구분했다. RDKit으로 구한 부분구조의 mol2vec 벡터를 역할별 attention으로 합치고 DFT 특성을 더했다.
2. **수율 계산** — 촉매 반응 단계를 따라 성분 벡터를 결합했다. 산화적 첨가, 탈양성자화, 환원적 제거의 점수로 촉매 순환 점수를 구하고 비활성화 점수와 함께 수율로 변환했다.
3. **대조 실험** — 학습 파라미터 수(각 164,740개)와 수율 계산식을 유지하면서 성분 간 연결을 바꿨다. 대조 모델에서는 아릴 할라이드를 탈양성자화 단계에 입력하고, 첨가제는 양쪽 모두 비활성화 경로에 두었다.

## 미학습 첨가제에 대한 예측

Test1–4는 각각 첨가제 17종으로 학습하고 나머지 5종으로 평가한다. 각 분할에서 5개 시드의 예측값을 평균한 뒤 R²를 계산했다. 마지막 열은 네 분할의 R²를 반올림 전에 평균한 값이다.

| 모델 | Test1 | Test2 | Test3 | Test4 | 평균 R² |
| --- | ---: | ---: | ---: | ---: | ---: |
| 메커니즘 기반 모델 (`final`) | 0.853 | 0.767 | 0.533 | 0.561 | 0.678 |
| 같은 연결에 MLP 출력층 적용 (`mlp_head`) | 0.793 | 0.782 | 0.543 | 0.535 | 0.663 |

- **연결 순서** — `final`은 연결을 바꾼 `wrong_kinetic`보다 네 분할 중 두 곳에서만 높은 R²를 기록했다. 대조 모델의 평균은 0.673이었다(보고서 표 5).
- **분자 표현** — Test4에서 같은 MLP 출력층과 원래 연결을 사용했을 때 DFT 특성을 추가하면 시드별 R²의 평균이 0.26에서 0.52로 높아졌다. 이 수치는 위 표의 앙상블 R²와 계산 방식이 다르다.
- **해석의 한계** — 같은 분할의 시드들은 학습 데이터를 공유한다. 실제 반응 단계를 검증하려면 농도나 시간에 따른 수율 등 추가 관측이 필요하다.

무작위 분할 3개에서 최종 모델의 평균 R²는 0.891이었다. 이 경우 모든 평가 첨가제가 학습에도 등장한다. 미학습 첨가제에 대한 일반화는 위의 Test1–4로 평가했다.

<a id="run"></a>
## 실행 방법

저장된 표와 그래프는 [노트북 6절](yield_prediction.ipynb)에서 바로 볼 수 있다. 원래 Colab 실행의 결과를 보존했고, 공개본에서는 개인 드라이브 경로를 상대 경로로 바꿨다. 보고서의 그림 1은 원문에 인용한 문헌을 바탕으로 다시 그렸다.

### 1. 환경 준비

Python 3.11 및 Git을 권장한다. 아래 명령은 저장소의 최상위 폴더에서 실행한다. `requirements.txt`는 재실행을 위한 권장 범위이며 원래 Colab 환경의 정확한 버전 기록은 남아 있지 않다.

```bash
python -m venv .venv
```

Windows PowerShell에서는 `.\.venv\Scripts\Activate.ps1`, macOS와 Linux에서는 `source .venv/bin/activate`로 환경을 활성화한다.

```bash
python -m pip install -r requirements.txt
python prepare_data.py
```

스크립트는 [반응 데이터](https://github.com/rxn4chemistry/rxn_yields)와 [DFT 특성 및 SMILES](https://github.com/doylelab/rxnpredict)를 내려받는다. 각 시트의 행 수, 수율 범위, 학습·평가 첨가제 중복을 검사한다. 원본 파일이 있다면 `data/Dreher_and_Doyle_input_data.xlsx`에 먼저 복사하면 된다. 시트의 행 순서가 분할을 결정하므로 정렬하지 않는다.

### 2. 사전학습 모델 준비

[Mol2vec 원본 저장소](https://github.com/samoturk/mol2vec)의 출처와 파일을 확인하고 신뢰하는 경우에만 아래 명령으로 준비한다. Gensim이 읽는 pickle 파일은 로드할 때 코드를 실행할 수 있다. 원본 저장소의 모델 폴더에 있는 보조 파일도 함께 유지한다.

```bash
git clone --depth 1 https://github.com/samoturk/mol2vec.git data/mol2vec
python -m jupyterlab
```

노트북은 `data/mol2vec/examples/models/model_300dim.pkl`을 읽는다. 입력 파일과 사전학습 모델은 이 저장소에 포함하지 않았다.

### 3. 학습 및 평가

`yield_prediction.ipynb`를 열고 위에서 아래로 실행한다. 원래 실험은 CUDA 환경에서 실행했다. CPU에서도 실행 경로가 있지만 전체 학습에는 시간이 걸린다.

- 1–3절에서 데이터 분할, 분자 표현, 모델 정의, 학습 조건을 확인한다.
- 4–5절에서 교차 검증으로 모델 차원과 dropout을 선택한 뒤 시드별 모델을 학습한다. 원래 실행에서 선택한 값은 64와 0.1이다.
- 6절에서 지표와 그래프를 생성한다. 표 6의 단계별 점수는 두 모델을 별도로 재학습해 계산한다.
- 학습 결과는 `results/`에 저장한다. 실험을 재개하면 이전 결과를 재사용한다. 데이터나 설정을 바꾸면 기존 폴더를 옮기고 새 커널로 시작한다.

### 데이터와 참고 문헌

- Ahneman et al. (2018). [Predicting reaction performance in C–N cross-coupling using machine learning](https://doi.org/10.1126/science.aar5169). *Science*.
- Jaeger, Fulle & Turk (2018). [Mol2vec](https://doi.org/10.1021/acs.jcim.7b00616). *Journal of Chemical Information and Modeling*.
- [RXN yield prediction의 Buchwald–Hartwig 분할](https://rxn4chemistry.github.io/rxn_yields/results_evaluation_of_buchwald_hartwig_yields_prediction/). 문헌 비교값과 추가 출처는 보고서 15쪽 참고.
