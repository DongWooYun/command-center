"""작업 단계(START/END/RUN) 기록 CLI 도구.

사용 예:
  python scripts/step_log.py start --step "Step 2-B" --plan "외부 세션 기록 도구 작성" --files "scripts/step_log.py"
  python scripts/step_log.py end --step "Step 2-B" --done "step_log.py 구현 완료" --files "scripts/step_log.py" --next "동작 테스트"
  python scripts/step_log.py run --step "Step 2-B" --title "테스트 실행" -- pytest -q
"""
import argparse
from pathlib import Path
import subprocess
import sys

ROOT_DIR = Path(__file__).resolve().parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from scripts.work_log import log_end, log_start  # noqa: E402

try:
    from scripts.work_log import log_error  # type: ignore  # noqa: E402
except ImportError:
    log_error = None


def _cmd_start(args):
    ok = log_start(
        step=args.step,
        plan=args.plan,
        ref_files=args.files,
        title=args.title,
    )
    print(f"[step_log] START 기록 {'성공' if ok else '실패'}")
    return 0 if ok else 1


def _cmd_end(args):
    ok = log_end(
        step=args.step,
        done_point=args.done,
        ref_files=args.files,
        next_todo=args.next,
        title=args.title,
    )
    print(f"[step_log] END 기록 {'성공' if ok else '실패'}")
    return 0 if ok else 1


def _cmd_run(args):
    cmd = args.command
    if cmd and cmd[0] == "--":
        cmd = cmd[1:]
    if not cmd:
        print("[step_log] 실행할 명령을 '-- <명령>' 형태로 지정해 주세요.")
        return 2

    log_start(
        step=args.step,
        plan=args.plan or f"명령 실행: {' '.join(cmd)}",
        ref_files=args.files,
        title=args.title or f"{args.step} 실행 시작",
    )

    try:
        completed = subprocess.run(cmd, cwd=str(ROOT_DIR), check=False)
        rc = completed.returncode
    except Exception as exc:
        msg = f"명령 실행 예외: {type(exc).__name__}: {exc}"
        if callable(log_error):
            log_error(
                step=args.step,
                error=msg,
                ref_files=args.files,
                title=args.title or f"{args.step} 실행 오류",
            )
        else:
            log_end(
                step=args.step,
                done_point=f"오류: {msg}",
                ref_files=args.files,
                next_todo=args.next,
                title=args.title or f"{args.step} 실행 오류",
            )
        print(f"[step_log] {msg}")
        return 1

    if rc == 0:
        ok = log_end(
            step=args.step,
            done_point=args.done or f"명령 성공(exit 0): {' '.join(cmd)}",
            ref_files=args.files,
            next_todo=args.next,
            title=args.title or f"{args.step} 실행 완료",
        )
        print(f"[step_log] 명령 성공(exit 0) / END 기록 {'성공' if ok else '실패'}")
        return 0

    err_msg = f"명령 실패(exit {rc}): {' '.join(cmd)}"
    if callable(log_error):
        log_error(
            step=args.step,
            error=err_msg,
            ref_files=args.files,
            title=args.title or f"{args.step} 실행 오류",
        )
    else:
        log_end(
            step=args.step,
            done_point=f"오류: {err_msg}",
            ref_files=args.files,
            next_todo=args.next,
            title=args.title or f"{args.step} 실행 오류",
        )
    print(f"[step_log] {err_msg}")
    return rc


def build_parser():
    parser = argparse.ArgumentParser(description="Notion 작업 로그 START/END/RUN 기록 도구")
    sub = parser.add_subparsers(dest="subcommand", required=True)

    p_start = sub.add_parser("start", help="작업 시작(START) 기록")
    p_start.add_argument("--step", required=True, help="단계 (예: Step 2-B, 기타)")
    p_start.add_argument("--plan", default="", help="이번에 할 일 요약")
    p_start.add_argument("--files", default="", help="참조 파일 경로")
    p_start.add_argument("--title", default="", help="로그 제목")
    p_start.set_defaults(func=_cmd_start)

    p_end = sub.add_parser("end", help="작업 종료(END) 기록")
    p_end.add_argument("--step", required=True, help="단계 (예: Step 2-B, 기타)")
    p_end.add_argument("--done", required=True, help="완료 지점/결과 요약")
    p_end.add_argument("--files", default="", help="참조 파일 경로")
    p_end.add_argument("--next", default="", help="다음 할 일")
    p_end.add_argument("--title", default="", help="로그 제목")
    p_end.set_defaults(func=_cmd_end)

    p_run = sub.add_parser("run", help="명령 실행 전후 START/END/오류 자동 기록")
    p_run.add_argument("--step", required=True, help="단계 (예: Step 2-B, 기타)")
    p_run.add_argument("--plan", default="", help="실행 목적 요약")
    p_run.add_argument("--done", default="", help="성공 시 완료 요약")
    p_run.add_argument("--files", default="", help="참조 파일 경로")
    p_run.add_argument("--next", default="", help="다음 할 일")
    p_run.add_argument("--title", default="", help="로그 제목")
    p_run.add_argument("command", nargs=argparse.REMAINDER, help="실행할 명령 (-- 뒤 입력)")
    p_run.set_defaults(func=_cmd_run)

    return parser


def main():
    parser = build_parser()
    args = parser.parse_args()
    return args.func(args)


if __name__ == "__main__":
    sys.exit(main())