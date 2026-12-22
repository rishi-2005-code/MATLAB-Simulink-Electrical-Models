function tests = test_runner_contract
tests = functiontests(localfunctions);
end

function testUnknownParameter(testCase)
verifyError(testCase,@() simulate_model('buck',struct('not_a_parameter',1)), 'models:Parameter');
end

function testBuckOutput(testCase)
data = simulate_model('buck');
verifyTrue(testCase,istable(data));
verifyTrue(testCase,all(diff(data.time_s)>0));
verifyTrue(testCase,all(isfinite(table2array(data)),'all'));
verifyEqual(testCase,data.time_s(1),0);
end
