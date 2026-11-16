export interface CountryOption {
  label: string
  region: 'East Africa' | 'West Africa' | 'Southern Africa'
}

export const SSA_COUNTRIES: CountryOption[] = [
  // East Africa
  { label: 'Burundi',       region: 'East Africa' },
  { label: 'Comoros',       region: 'East Africa' },
  { label: 'Djibouti',      region: 'East Africa' },
  { label: 'Eritrea',       region: 'East Africa' },
  { label: 'Ethiopia',      region: 'East Africa' },
  { label: 'Kenya',         region: 'East Africa' },
  { label: 'Madagascar',    region: 'East Africa' },
  { label: 'Malawi',        region: 'East Africa' },
  { label: 'Mauritius',     region: 'East Africa' },
  { label: 'Mozambique',    region: 'East Africa' },
  { label: 'Rwanda',        region: 'East Africa' },
  { label: 'Seychelles',    region: 'East Africa' },
  { label: 'Somalia',       region: 'East Africa' },
  { label: 'South Sudan',   region: 'East Africa' },
  { label: 'Tanzania',      region: 'East Africa' },
  { label: 'Uganda',        region: 'East Africa' },
  { label: 'Zambia',        region: 'East Africa' },
  { label: 'Zimbabwe',      region: 'East Africa' },

  // West Africa
  { label: 'Benin',                    region: 'West Africa' },
  { label: 'Burkina Faso',             region: 'West Africa' },
  { label: 'Cabo Verde',               region: 'West Africa' },
  { label: 'Cameroon',                 region: 'West Africa' },
  { label: 'Central African Republic', region: 'West Africa' },
  { label: 'Chad',                     region: 'West Africa' },
  { label: 'Congo (Brazzaville)',      region: 'West Africa' },
  { label: 'Congo (DRC)',              region: 'West Africa' },
  { label: 'Côte d\'Ivoire',           region: 'West Africa' },
  { label: 'Equatorial Guinea',        region: 'West Africa' },
  { label: 'Gabon',                    region: 'West Africa' },
  { label: 'Gambia',                   region: 'West Africa' },
  { label: 'Ghana',                    region: 'West Africa' },
  { label: 'Guinea',                   region: 'West Africa' },
  { label: 'Guinea-Bissau',            region: 'West Africa' },
  { label: 'Liberia',                  region: 'West Africa' },
  { label: 'Mali',                     region: 'West Africa' },
  { label: 'Mauritania',               region: 'West Africa' },
  { label: 'Niger',                    region: 'West Africa' },
  { label: 'Nigeria',                  region: 'West Africa' },
  { label: 'São Tomé and Príncipe',    region: 'West Africa' },
  { label: 'Senegal',                  region: 'West Africa' },
  { label: 'Sierra Leone',             region: 'West Africa' },
  { label: 'Togo',                     region: 'West Africa' },

  // Southern Africa
  { label: 'Angola',       region: 'Southern Africa' },
  { label: 'Botswana',     region: 'Southern Africa' },
  { label: 'Eswatini',     region: 'Southern Africa' },
  { label: 'Lesotho',      region: 'Southern Africa' },
  { label: 'Namibia',      region: 'Southern Africa' },
  { label: 'South Africa', region: 'Southern Africa' },
]

export const SSA_REGIONS = ['East Africa', 'West Africa', 'Southern Africa'] as const
