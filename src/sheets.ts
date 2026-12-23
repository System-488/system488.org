// Every top-level page, in order. `main` pages are in the header; all of them
// are in the title block at the foot of each page.
export const sheets = [
  { href: '/', label: 'System 488' },
  { href: '/kits/', label: 'Kits', main: true },
  { href: '/builds/', label: 'Builds', main: true },
  { href: '/parts/', label: 'Parts', main: true },
  { href: '/techniques/', label: 'Techniques', main: true },
  { href: '/standard/', label: 'Standard', main: true },
  { href: '/share/', label: 'Share', main: true },
  { href: '/why/', label: 'Why' },
  { href: '/make/', label: 'Make a part' },
  { href: '/competitions/', label: 'Competitions' },
  { href: '/teach/', label: 'Teach' },
  { href: '/agents/', label: 'For AI agents' },
];

export const groups = [
  { id: 'robots', label: 'Robot bodies' },
  { id: 'grippers', label: 'Grippers' },
  { id: 'cameras', label: 'Cameras and sensors' },
  { id: 'frames', label: 'Frames and brackets' },
] as const;

export const donate = 'https://secure.givelively.org/donate/the-league-of-amazing-programmers';
