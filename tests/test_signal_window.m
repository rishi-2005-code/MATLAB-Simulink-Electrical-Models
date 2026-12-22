function tests = test_signal_window
tests = functiontests(localfunctions);
end
function testInterpolation(testCase)
[t,y]=signal_window([0 1 3],[0 2 6],0.5,2);
verifyEqual(testCase,t,[.5;1;2]);
verifyEqual(testCase,y,[1;2;4],'AbsTol',1e-12);
end
function testOutside(testCase)
verifyError(testCase,@() signal_window([0 1],[0 1],0,2),'models:Window');
end
