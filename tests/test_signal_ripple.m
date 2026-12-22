function tests = test_signal_ripple
tests = functiontests(localfunctions);
end
function testExcludesStartup(testCase)
verifyEqual(testCase,signal_ripple([0 1 2 3],[10 1 2 1],1),1);
end
function testEmptyWindow(testCase)
verifyError(testCase,@() signal_ripple([0 1 2],[1 2 3],2),'models:Window');
end
