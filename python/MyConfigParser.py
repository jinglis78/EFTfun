"""Config parsing with consume-on-read helpers and wildcard expansion."""

from collections import OrderedDict
from configparser import ConfigParser, SafeConfigParser
import itertools
import os
import re

import Utils


class MyConfigParser(SafeConfigParser):
    """ConfigParser that removes options after they are consumed."""

    def getAndRm(self, section, option):
        val = self.get(section, option)
        self.remove_option(section, option)
        return val

    def getbooleanAndRm(self, section, option):
        val = self.getboolean(section, option)
        self.remove_option(section, option)
        return val

    def itemsAndRm(self, section):
        items = self.items(section)
        self.remove_section(section)
        return items


def expandCfg(cfg_name, overrides, static):
    """Expand wildcards and CLI overrides into a ``*.exp`` config file."""
    if static:
        assert os.path.exists(cfg_name + '.exp')
        assert len(overrides) == 0
        return cfg_name + '.exp'

    replacements = {}
    for ovr in overrides:
        left, value = ovr.split('=', 1)
        section, option = left.split('.', 1)
        replacements.setdefault(section, {})[option] = value

    parser = ConfigParser()
    parser.optionxform = str
    parser.read(cfg_name)

    wildcards = {}
    if parser.has_section('Variables'):
        for key, values in parser.items('Variables'):
            wildcards[key] = Utils.split(values)

    sections_new = OrderedDict()
    for section in parser.sections():
        sections_new[section] = OrderedDict(parser.items(section))

    for section, options in replacements.items():
        for option, value in options.items():
            print('will try to override option', option, 'in section', section, 'in', cfg_name, 'with', value)
            if section in sections_new:
                if option in sections_new[section]:
                    print('replacing old value', sections_new[section][option], 'with', value)
                else:
                    print('adding new option', option, 'with value', value)
                sections_new[section][option] = value
            else:
                print('adding new section', section, 'and new option', option, 'with value', value)
                sections_new[section] = OrderedDict([(option, value)])

    for section in sections_new:
        for option in list(sections_new[section]):
            value = sections_new[section][option]
            for wc, wc_values in wildcards.items():
                token = '$(' + wc + ')'
                if token in sections_new[section][option]:
                    sections_new[section][option] = sections_new[section][option].replace(
                        token, ' '.join(wc_values)
                    )
                if token in option:
                    new_option = option.replace(token, ' '.join(wc_values))
                    if new_option not in sections_new[section]:
                        sections_new[section][new_option] = value

    for section in sections_new:
        for option in list(sections_new[section]):
            for wc, wc_values in wildcards.items():
                if '@(' + wc + ')' in option:
                    for replacement in wc_values:
                        new_option = option.replace('@(' + wc + ')', replacement)
                        if new_option not in sections_new[section]:
                            sections_new[section][new_option] = sections_new[section][option].replace(
                                '@(' + wc + ')', replacement
                            )

    for section in sections_new:
        for option, value in list(sections_new[section].items()):
            for wc, wc_values in wildcards.items():
                matches = re.findall(r'@\(' + wc + r'\d+\)', option)
                if matches:
                    for combo in itertools.product(wc_values, repeat=len(matches)):
                        new_option = option
                        new_value = value
                        for match, replacement in zip(matches, combo):
                            new_option = new_option.replace(match, replacement)
                            new_value = new_value.replace(match, replacement)
                        if new_option not in sections_new[section]:
                            sections_new[section][new_option] = new_value

    for section in sections_new:
        for option, value in list(sections_new[section].items()):
            for wc in wildcards:
                matches = re.findall(r'@\(' + wc + r'\d*\)', option)
                if '$(' + wc + ')' in value or '$(' + wc + ')' in option or matches:
                    sections_new[section].pop(option, None)

    config_new = ConfigParser()
    config_new.optionxform = str
    for section in sections_new:
        config_new.add_section(section)
        for key, value in sections_new[section].items():
            config_new.set(section, key, value)
    config_new.remove_section('Variables')

    new_cfg_name = cfg_name + '.exp'
    with open(new_cfg_name, 'w') as configfile:
        config_new.write(configfile)
    return new_cfg_name
