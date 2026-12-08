"""Generate a CCDY config folder and run scripts from processing/templates."""
from pathlib import Path
import argparse
import os
import re
import shutil

from processingUtils import Processor

REPO_ROOT = Path(__file__).resolve().parents[1]


def parse_args():
    parser = argparse.ArgumentParser(
        description='Copy CCDY templates into configs/CCDY_u35_1d_<name>/ and write matching run scripts.'
    )
    parser.add_argument(
        '--basedir',
        default=str(REPO_ROOT) + '/',
        help='eft-fun repository root (trailing slash is added if missing).',
    )
    parser.add_argument(
        '--name',
        default='DYTurbo_27-02-25_68',
        help='Unique tag: used for configs/, scripts/, and results/ folder names.',
    )
    parser.add_argument(
        '--templates',
        default='DYTurbo_68',
        help='Subfolder of processing/templates that holds mt_{el,mu,elmu}.cfg.',
    )
    return parser.parse_args()


def main():
    args = parse_args()
    basedir = args.basedir if args.basedir.endswith('/') else args.basedir + '/'
    processor = Processor(basedir, args.name)

    config_folder = processor.config_dir
    template_folder = processor.template_dir
    templates = args.templates

    el_template = template_folder + templates + '/mt_el.cfg'
    mu_template = template_folder + templates + '/mt_mu.cfg'
    elmu_template = template_folder + templates + '/mt_elmu.cfg'

    for file in os.listdir(template_folder):
        source_file = os.path.join(template_folder, file)
        if os.path.isfile(source_file) and re.match(r'.*\.cfg$', file):
            shutil.copy(source_file, config_folder)

    print("Copied Tutorial.cfg's")

    shutil.copy(el_template, config_folder)
    shutil.copy(mu_template, config_folder)
    shutil.copy(elmu_template, config_folder)
    print('Copied mt_{elmu/el/mu}.cfg')

    processor.dataConfig(elmu_template)
    processor.dataConfig(el_template)
    processor.dataConfig(mu_template)
    print('Made data configs')

    processor.makeScriptsDir()
    print('Made scripts')
    print('All configs in', config_folder)


if __name__ == '__main__':
    main()
