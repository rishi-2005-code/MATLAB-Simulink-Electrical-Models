function tests = test_trajectory_error
tests = functiontests(localfunctions);
end

function testKnownDifference(testCase)
r = trajectory_error([1 2; 3 4],[2 2; 4 6]);
verifyEqual(testCase,r.rms,[1 sqrt(2)],'AbsTol',1e-12);
verifyEqual(testCase,r.max_abs,[1 2]);
end

function testIdentical(testCase)
r = trajectory_error([1;2],[1;2]);
verifyEqual(testCase,r.rms,0);
verifyEqual(testCase,r.max_abs,0);
end

function testRejectMismatch(testCase)
verifyError(testCase,@() trajectory_error([1 2],[1;2]),'trajectory_error:InvalidInput');
verifyError(testCase,@() trajectory_error([1 NaN],[1 2]),'trajectory_error:InvalidInput');
end
