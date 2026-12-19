import copy
import unittest
import agent_control as a
from test_agent_control import state, NativeFixture, arguments, CHALLENGE, EPOCH, Unavailable

def omit_armor(obj):
    obj['actions'] = [d for d in obj['actions'] if d['id'] != 'open_soldier_armor']
    return obj

class ArmorOfferTests(unittest.TestCase):
    def test_known_painted_armor_can_be_unavailable(self):
        offered = state(screen='soldier_info')
        a.validate_state(offered, CHALLENGE, EPOCH)
        omitted = omit_armor(copy.deepcopy(offered))
        self.assertTrue(any(b['id'] == 'armor' for b in omitted['visible']['buttons']))
        a.validate_state(omitted, CHALLENGE, EPOCH)

    def test_only_armor_omission_is_allowed(self):
        valid = state(screen='soldier_info')
        for how in ('no_armor_caption','no_close_action','duplicate','unknown','bad_stats'):
            obj = copy.deepcopy(valid)
            if how == 'no_armor_caption':
                obj['visible']['buttons'] = [b for b in obj['visible']['buttons'] if b['id'] != 'armor']
            elif how == 'no_close_action':
                obj['actions'] = [d for d in obj['actions'] if d['id'] != 'close_soldier_info']
            elif how == 'duplicate':
                obj['actions'].append(copy.deepcopy(obj['actions'][0]))
            elif how == 'unknown':
                obj['actions'][0]['id'] = 'unknown_armor_action'
            else:
                obj['visible']['stats'] = None
            with self.subTest(how=how), self.assertRaises(Unavailable):
                a.validate_state(obj, CHALLENGE, EPOCH)

    def test_old_and_unoffered_fresh_requests_never_reach_native(self):
        away = False
        def transform(kind, obj):
            if away and obj.get('state') == 'soldier_info':
                omit_armor(obj)
            return obj
        native = NativeFixture(screen='soldier_info', transform=transform)
        self.addCleanup(native.close)
        ready = native.client.observe()
        away = True
        out = native.client.observe()
        self.assertNotIn('open_soldier_armor', {d['id'] for d in out['actions']})
        count = len(native.requests)
        for observation in (ready, out):
            with self.assertRaises(Unavailable):
                native.client.execute(**arguments(observation, action='open_soldier_armor'))
        self.assertEqual(len(native.requests), count)
