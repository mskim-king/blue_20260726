#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import csv
import json
from pathlib import Path

def main():
    # 경로 설정
    base_dir = Path(__file__).parent.resolve()
    cases_csv_path = base_dir / "청렴신고_사건데이터.csv"
    edu_csv_path = base_dir / "청렴교육_현황.csv"
    summary_csv_path = base_dir / "결과_요약.csv"
    
    # 웹용 JSON 저장 경로
    web_dir = base_dir / "web"
    web_dir.mkdir(exist_ok=True)
    data_json_path = web_dir / "data.json"

    # 1. 청렴신고 사건데이터 로드 및 분석
    if not cases_csv_path.exists():
        print(f"[Error] {cases_csv_path.name} 파일이 존재하지 않습니다.")
        return

    cases = []
    with open(cases_csv_path, mode="r", encoding="utf-8-sig") as f:
        reader = csv.DictReader(f)
        for row in reader:
            cases.append(row)

    total_cases = len(cases)
    
    # 처리 완료된 사건 수 (상태가 '처리완료'인 건수)
    completed_cases = sum(1 for row in cases if row["처리상태"] == "처리완료")
    
    # 평균 처리기간 (상태가 '처리완료'이면서 처리기간_일 값이 있는 건들의 평균)
    processing_days = []
    for row in cases:
        if row["처리상태"] == "처리완료" and row["처리기간_일"]:
            try:
                processing_days.append(int(row["처리기간_일"]))
            except ValueError:
                pass
    
    if processing_days:
        avg_processing_days = int(round(sum(processing_days) / len(processing_days)))
    else:
        avg_processing_days = 0

    # 신고유형별 사건 수 계산
    case_types = {}
    for row in cases:
        ctype = row["신고유형"]
        if ctype:
            case_types[ctype] = case_types.get(ctype, 0) + 1

    # 2. 청렴교육 현황 로드 및 분석
    if not edu_csv_path.exists():
        print(f"[Error] {edu_csv_path.name} 파일이 존재하지 않습니다.")
        return

    edu_data = []
    with open(edu_csv_path, mode="r", encoding="utf-8-sig") as f:
        reader = csv.DictReader(f)
        for row in reader:
            edu_data.append(row)

    # 기관유형별 평균 이수율 계산 (이수율이 비어있지 않은 것만 계산)
    edu_by_type = {}
    for row in edu_data:
        itype = row["기관유형"]
        rate_str = row["교육이수율"]
        if itype and rate_str:
            try:
                rate = float(rate_str)
                if itype not in edu_by_type:
                    edu_by_type[itype] = []
                edu_by_type[itype].append(rate)
            except ValueError:
                pass

    avg_rate_by_type = {}
    for itype, rates in edu_by_type.items():
        if rates:
            avg_rate_by_type[itype] = round(sum(rates) / len(rates), 2)

    # 3. 결과 콘솔 출력
    print(f"[OK] 신고 {total_cases}건 분석 -> 결과_요약.csv")
    print(f" 총 사건: {total_cases}건 / 처리 완료: {completed_cases}건 / 평균 처리: {avg_processing_days}일")
    print("\n[신고유형별 사건 수]")
    for ctype, count in sorted(case_types.items(), key=lambda x: x[1], reverse=True):
        print(f" - {ctype}: {count}건")
        
    print("\n[기관유형별 평균 이수율]")
    for itype, rate in sorted(avg_rate_by_type.items(), key=lambda x: x[1], reverse=True):
        print(f" - {itype}: {rate:.2f}%")

    # 4. 결과_요약.csv 생성
    with open(summary_csv_path, mode="w", encoding="utf-8-sig", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["구분", "항목", "값"])
        writer.writerow(["기본통계", "총 신고 사건 수", total_cases])
        writer.writerow(["기본통계", "처리 완료된 사건 수", completed_cases])
        writer.writerow(["기본통계", "평균 처리기간 (일)", avg_processing_days])
        
        for ctype, count in sorted(case_types.items(), key=lambda x: x[1], reverse=True):
            writer.writerow(["신고유형별 사건 수", ctype, count])
            
        for itype, rate in sorted(avg_rate_by_type.items(), key=lambda x: x[1], reverse=True):
            writer.writerow(["기관유형별 평균 이수율(%)", itype, f"{rate:.2f}"])

    # 5. 웹 페이지용 정제 데이터 JSON 생성 (data.json)
    web_data = {
        "summary": {
            "total_cases": total_cases,
            "completed_cases": completed_cases,
            "avg_processing_days": avg_processing_days
        },
        "case_types": case_types,
        "avg_rate_by_type": avg_rate_by_type,
        "cases": cases
    }
    
    with open(data_json_path, mode="w", encoding="utf-8") as f:
        json.dump(web_data, f, ensure_ascii=False, indent=2)

if __name__ == "__main__":
    main()
