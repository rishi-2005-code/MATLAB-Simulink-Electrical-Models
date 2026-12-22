function tests = test_signal_rms
tests = functiontests(localfunctions);
end
function testConstantSignal(testCase)
verifyEqual(testCase,signal_rms([0 1 3],[4 4 4]),4,'AbsTol',1e-12);
end
function testIrregularGrid(testCase)
verifyEqual(testCase,signal_rms([0 1 3],[0 2 2]),sqrt(10/3),'AbsTol',1e-12);
end
function testRejectsDuplicates(testCase)
verifyError(testCase,@() signal_rms([0 0],[1 2]),'models:SampleGrid');
end
