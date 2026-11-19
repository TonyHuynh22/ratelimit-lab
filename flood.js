import http from 'k6/http';

export const options = {
  scenarios: {
    flood: {
      executor: 'constant-arrival-rate',
      rate: 500,
      timeUnit: '1s',
      duration: '30s',
      preAllocatedVUs: 50,
      maxVUs: 500,
    },
  },
};

export default function () {
  const id = `attack-${__ENV.RUN_ID}-${__VU}-${__ITER}`;
  http.get(`http://10.73.10.10/?id=${id}`, { timeout: '2s' });
}
