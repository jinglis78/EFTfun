"""Helpers for splitting scans across local cores or batch jobs."""

from functools import reduce
from operator import mul
import logging
import multiprocessing
import os
import stat
import subprocess
import time


def prepareScripts(outname, options, pois, njobs, nsteps):
    if len(nsteps) == 1:
        nsteps = nsteps * len(pois)
    assert len(nsteps) == len(pois)

    total_nsteps = reduce(mul, nsteps)
    nsteps_job = total_nsteps // njobs
    remainder = total_nsteps % njobs
    first = 0

    if '/' not in outname:
        outname = os.path.join('results', outname)
    if not os.path.exists(outname):
        os.makedirs(outname)

    jobs = []
    options_dict = vars(options)
    for ijob in range(njobs):
        jobname = os.path.join(outname, 'job_{}'.format(ijob))
        last = first + nsteps_job
        if remainder > 0:
            last += 1
            remainder -= 1
        new_options = {
            'method': 'scan',
            'first': first,
            'last': last,
            'njobs': 1,
            'outname': jobname,
        }
        with open(jobname + '.sh', 'w') as script:
            script.write('#!/usr/bin/env bash\n')
            script.write('cd ' + os.getcwd() + '\n')
            script.write('./bin/eftfun.py')
            for name, value in options_dict.items():
                if name in new_options or value is None:
                    continue
                if isinstance(value, bool):
                    if value:
                        script.write(' --{}'.format(name))
                else:
                    script.write(' --{} {}'.format(name, value))
            for name, value in new_options.items():
                script.write(' --{} {}'.format(name, value))
            script.write(' --parallel_job --quiet\n')
            script.write('touch {}.done\n'.format(jobname))
        chmodX(jobname + '.sh')
        jobs.append(jobname)
        first = last

    combined = os.path.join(outname, 'combined')
    os.makedirs(combined)
    plot_script = os.path.join(outname, 'plot.sh')
    with open(plot_script, 'w') as script:
        script.write('#!/usr/bin/env bash\n')
        script.write('cd ' + os.getcwd() + '\n')
        script.write('./bin/eftfun.py -i "{}" -m collect -p {}  -o {}'.format(
            ' '.join(j + '.root' for j in jobs),
            ','.join(pois),
            combined,
        ))
    chmodX(plot_script)
    return jobs


def chmodX(fn):
    st = os.stat(fn)
    os.chmod(fn, st.st_mode | stat.S_IEXEC)


def runParallel(parallel_jobs, cluster=None):
    outfiles = [j.replace('.sh', '.root') for j in parallel_jobs]
    donefiles = [j.replace('.sh', '.done') for j in parallel_jobs]
    for done in donefiles:
        if os.path.exists(done):
            raise Exception('This job was already run (maybe try a clean directory?)', done.replace('.done', ''))

    submitJobs(parallel_jobs, donefiles, cluster)
    for done in donefiles:
        if not os.path.exists(done):
            raise Exception('This job did not run?', done.replace('.done', ''))
    for outfile in outfiles:
        if not os.path.exists(outfile):
            raise Exception('Missing outfile', outfile)
    return outfiles


def submitJobs(scripts, outputs, cluster):
    ncores = multiprocessing.cpu_count()
    running = []
    expected = []
    to_submit = list(scripts)
    to_expect = list(outputs)
    while to_submit or running:
        for script, output in list(zip(running, expected)):
            if os.path.exists(output):
                running.remove(script)
                expected.remove(output)
                logging.info('finished ' + script)

        nsubmit = min(len(to_submit), ncores - len(running))
        for script, output in zip(to_submit[:nsubmit], to_expect[:nsubmit]):
            to_submit.remove(script)
            to_expect.remove(output)
            running.append(script)
            expected.append(output)
            if cluster is None:
                runLocal(script)
            elif cluster == 'condor':
                runCondor(script)
            else:
                raise Exception('Cluster type ' + str(cluster) + ' not implemented')
        time.sleep(3)


def runLocal(script):
    logging.info('running ' + script)
    subprocess.Popen([script], stdout=None, stderr=None, stdin=None)


def runCondor(script):
    raise Exception('Not yet implemented')
