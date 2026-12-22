function tests = test_signal_energy
tests = functiontests(localfunctions);
end
function testSignedPower(testCase)
verifyEqual(testCase,signal_energy([0 1 3],[10 10 -10]),10,'AbsTol',1e-12);
end
function testRejectsReversed(testCase)
verifyError(testCase,@() signal_energy([1 0],[1 2]),'models:SampleGrid');
end
