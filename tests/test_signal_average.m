function tests = test_signal_average
tests = functiontests(localfunctions);
end
function testLinearRamp(testCase)
verifyEqual(testCase,signal_average([0 1 4],[0 1 4]),2,'AbsTol',1e-12);
end
function testMismatch(testCase)
verifyError(testCase,@() signal_average([0 1 2],[1 2]),'models:SampleGrid');
end
