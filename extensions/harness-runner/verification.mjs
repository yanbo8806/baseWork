/** Only platform-run process results count. Authored tests still need human business review. */
export function testOutcome(result,{custom=false,expectedTests=0,syntaxOk=true}={}){
  const count=label=>Number([...result.text.matchAll(new RegExp('^# '+label+' (\\d+)\\r?$','gm'))].at(-1)?.[1]||0)
  const passed=count('pass'),failed=count('fail'),cancelled=count('cancelled'),skipped=count('skipped'),todo=count('todo'),total=count('tests')
  const completed=passed>0&&total===passed&&failed===0&&cancelled===0&&skipped===0&&todo===0
  return {code:result.code,passed,failed,cancelled,skipped,todo,total,syntaxOk,
    ok:result.code===0&&syntaxOk&&completed&&(custom||passed===expectedTests),
    mode:custom?'agent-tests':'original-tests',requiresManualReview:custom}
}
