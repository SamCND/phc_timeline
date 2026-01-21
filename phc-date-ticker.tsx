import { useState, useEffect, useRef, useCallback } from 'react';

const MONTHS = ['JAN', 'FEB', 'MAR', 'APR', 'MAY', 'JUN', 'JUL', 'AUG', 'SEP', 'OCT', 'NOV', 'DEC'];
const DAYS_IN_MONTH = [31, 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31];

const TIMELINE = [
  { year: 1824, text: "Arrival of European explorers in Riverina" },
  { year: 1830, text: "Charles Sturt explores Murrumbidgee & Murray Rivers" },
  { year: 1840, text: "John Webster, John Howe & James McLaurin discover Edward River" },
  { year: 1842, text: "Squatting runs established throughout Edward River region" },
  { year: 1842, text: "Native Police active in Riverina" },
  { year: 1843, text: "First sheep shearing in the district" },
  { year: 1846, text: "Sandhills township established on north bank of Edward River" },
  { year: 1847, text: "Court of Petty Sessions & Wanderer Inn established at Sandhills" },
  { year: 1847, text: "Annual Edward River Cup race staged at Warbreccan Station" },
  { year: 1847, text: "James Maiden establishes first punt across Edward River" },
  { year: 1848, text: "Deniliquin township surveyed by Thomas Townsend" },
  { year: 1850, text: "Deniliquin township proclaimed" },
  { year: 1850, text: "Deniliquin postal service established" },
  { year: 1850, text: "George & Harriet Peppin with sons George & Frederick arrive in Australia" },
  { year: 1853, text: "Conargo Hotel built" },
  { year: 1856, text: "Deniliquin gaol, hospital & slab-hut school constructed" },
  { year: 1858, text: "William McKenzie's coach service established between Deniliquin & Moama" },
  { year: 1858, text: "Burchfield Bros & Co coachbuilders opens" },
  { year: 1858, text: "First Catholic Church completed" },
  { year: 1858, text: "Peppins purchase Wanganella Station" },
  { year: 1858, text: "Squatters meet at Deniliquin's Wanderer Inn to discuss separation from NSW" },
  { year: 1859, text: "First Anglican Church completed" },
  { year: 1859, text: "The Pastoral Times & Deniliquin Telegraph established" },
  { year: 1859, text: "Deniliquin Bank of NSW robbed of £5,000 cash, £2,100 gold & £30 silver" },
  { year: 1860, text: "Pine Ridge Hotel, Booroorban, built" },
  { year: 1861, text: "Robertson Land Act proclaimed" },
  { year: 1861, text: "Peppins commence importing high quality Merino Rams" },
  { year: 1861, text: "Anglican Church collapses during thunderstorm" },
  { year: 1861, text: "First free bridge across Edward River opens" },
  { year: 1862, text: "Deniliquin National School completed" },
  { year: 1862, text: "Peppins acquire Morago Run & build homestead" },
  { year: 1863, text: "Court house built" },
  { year: 1864, text: "National Bridge built of timber trusses" },
  { year: 1865, text: "Peppins import Emperor ram from Rambouillet France" },
  { year: 1866, text: "George Elliott's Riverine Brewery established" },
  { year: 1866, text: "St Paul's Anglican Church built" },
  { year: 1866, text: "Exchange Hotel established" },
  { year: 1867, text: "Edward River flood peaks at 9.3 metres" },
  { year: 1867, text: "Supreme Court Hotel established" },
  { year: 1868, text: "Deniliquin gazetted as municipality" },
  { year: 1868, text: "11 hotels operating in Deniliquin" },
  { year: 1868, text: "Post Office built at Cressy Street" },
  { year: 1869, text: "National Bridge toll house established" },
  { year: 1870, text: "Edward River record flood peaks at 9.7 metres" },
  { year: 1870, text: "20 hotels operating in Deniliquin" },
  { year: 1870, text: "Coach & Horses Hotel, Booroorban, built" },
  { year: 1871, text: "Methodist Church constructed" },
  { year: 1871, text: "Chong Gow is first man hanged at Deniliquin Gaol" },
  { year: 1875, text: "London Chartered Bank opens" },
  { year: 1876, text: "Pretty Pine Inn established" },
  { year: 1876, text: "Town Hall & clock tower completed" },
  { year: 1876, text: "Globe Hotel established" },
  { year: 1876, text: "St Michael's Catholic Church built" },
  { year: 1876, text: "Presbyterian Church completed" },
  { year: 1876, text: "Deniliquin to Moama railway opens" },
  { year: 1878, text: "Continental Hotel built" },
  { year: 1878, text: "Peppins sell Wanganella Station & flocks" },
  { year: 1879, text: "Deniliquin Public School replaces 1862 National School" },
  { year: 1880, text: "Public School principal's residence constructed" },
  { year: 1880, text: "Waring Gardens established" },
  { year: 1880, text: "Police Inspector's residence built" },
  { year: 1882, text: "Water supply tower, pumps & chimney constructed" },
  { year: 1882, text: "Henry Tester hung at Deniliquin Gaol" },
  { year: 1883, text: "Deniliquin Chinese population reaches 130" },
  { year: 1884, text: "Joseph Cordene hung at Deniliquin Gaol" },
  { year: 1884, text: "Mayrung Public School founded" },
  { year: 1887, text: "Deniliquin gasworks established" },
  { year: 1887, text: "New Court House completed" },
  { year: 1887, text: "Mechanical shearing machinery introduced" },
  { year: 1889, text: "Edward River flood peaks at 8.9 metres" },
  { year: 1896, text: "Replacement National Bridge constructed" },
  { year: 1896, text: "Aboriginal relocation to Moonahcullah Reserve commences" },
  { year: 1899, text: "Union Bank opens" },
  { year: 1902, text: "Boer War Memorial erected" },
  { year: 1905, text: "Noyes Lamp installed" },
  { year: 1917, text: "First aircraft lands at Deniliquin" },
  { year: 1917, text: "Edward River flood peaks at 9.66 metres" },
  { year: 1920, text: "Prince of Wales visits Wanganella Estate" },
  { year: 1922, text: "WW1 cenotaph established" },
  { year: 1931, text: "Edward River flood peaks at 9.08 metres" },
  { year: 1932, text: "Air Commodore Charles Kingsford-Smith visits in Southern Cross" },
  { year: 1935, text: "Stevens Weir built" },
  { year: 1935, text: "Mulwala Canal construction commences" },
  { year: 1935, text: "Wanganella Estate accidentally burns down" },
  { year: 1939, text: "Yarrawonga Weir completed" },
  { year: 1941, text: "RAAF No 7 Service Flying Training School established" },
  { year: 1942, text: "Rice crops sown in Southern Riverina due to WW2 food shortages" },
  { year: 1948, text: "Una Falkiner dies. Otway Falkiner commissions marble bust" },
  { year: 1951, text: "Australian wool price reaches record high" },
  { year: 1955, text: "Lawson Syphons completed" },
  { year: 1956, text: "Edward River flood peaks at 9.42 metres" },
  { year: 1956, text: "Shearers strike triggered by 10% wage decrease" },
  { year: 1962, text: "Moonahcullah Reserve Aboriginal mission closes" },
  { year: 1969, text: "Third National Bridge constructed" },
  { year: 1970, text: "Deniliquin Rice Mill opens" },
  { year: 1972, text: "Deniliquin Public School closes" },
  { year: 1975, text: "Edward River flood peaks at 9.11 metres" },
  { year: 1978, text: "Murdoch family buys Falkiner's stations" },
  { year: 1983, text: "Shearers strikes & violence erupt due to introduction of wide comb" },
  { year: 1988, text: "Peppin Heritage Centre established" },
  { year: 1999, text: "Inaugural Deni Ute Muster held" },
  { year: 2000, text: "Murdoch's sell FS Falkiner & Sons for $29 million" },
];

const isLeapYear = (y) => (y % 4 === 0 && y % 100 !== 0) || (y % 400 === 0);
const getDaysInMonth = (m, y) => m === 1 && isLeapYear(y) ? 29 : DAYS_IN_MONTH[m];
const dateToNum = (d, m, y) => y * 10000 + m * 100 + d;

export default function DateTicker() {
  const [day, setDay] = useState(1);
  const [month, setMonth] = useState(0);
  const [year, setYear] = useState(1824);
  const [isPlaying, setIsPlaying] = useState(false);
  const [baseMsPerMonth, setBaseMsPerMonth] = useState(3000);
  const [fontSize, setFontSize] = useState(100);
  const [lineHeight, setLineHeight] = useState(0.85);
  const [showControls, setShowControls] = useState(true);
  const [speedRanges, setSpeedRanges] = useState([]);
  const [currentEvents, setCurrentEvents] = useState([]);
  const [eventOpacity, setEventOpacity] = useState(0);
  
  const intervalRef = useRef(null);
  const currentSpeedRef = useRef(baseMsPerMonth);
  const prevYearRef = useRef(1824);
  
  const endYear = 2000;
  const startNum = dateToNum(1, 0, 1824);
  const endNum = dateToNum(31, 11, endYear);
  const currentNum = dateToNum(day, month, year);
  const progress = (currentNum - startNum) / (endNum - startNum);
  const isComplete = year >= endYear && month === 11;

  const getSpeedForDate = useCallback((d, m, y) => {
    const num = dateToNum(d, m, y);
    for (const range of speedRanges) {
      if (range.startNum <= num && num <= range.endNum) return range.speed;
    }
    return baseMsPerMonth;
  }, [speedRanges, baseMsPerMonth]);

  // Update events when year changes
  useEffect(() => {
    if (year !== prevYearRef.current) {
      prevYearRef.current = year;
      const events = TIMELINE.filter(e => e.year === year);
      if (events.length > 0) {
        setEventOpacity(0);
        setTimeout(() => {
          setCurrentEvents(events);
          setEventOpacity(1);
        }, 50);
      } else {
        setEventOpacity(0);
        setTimeout(() => setCurrentEvents([]), 300);
      }
    }
  }, [year]);

  const tick = useCallback(() => {
    setDay(prev => {
      const daysInCurrentMonth = getDaysInMonth(month, year);
      if (prev >= daysInCurrentMonth) {
        setMonth(prevM => {
          if (prevM >= 11) {
            setYear(prevY => prevY + 1);
            return 0;
          }
          return prevM + 1;
        });
        return 1;
      }
      return prev + 1;
    });
  }, [month, year]);

  useEffect(() => {
    if (isPlaying && !isComplete) {
      const target = getSpeedForDate(day, month, year);
      const diff = target - currentSpeedRef.current;
      if (Math.abs(diff) > 10) {
        currentSpeedRef.current += diff * 0.1;
      } else {
        currentSpeedRef.current = target;
      }
      const daysInMonth = getDaysInMonth(month, year);
      const msPerDay = currentSpeedRef.current / daysInMonth;
      intervalRef.current = setInterval(tick, Math.max(16, msPerDay));
    }
    return () => clearInterval(intervalRef.current);
  }, [isPlaying, isComplete, tick, month, year, getSpeedForDate, day]);

  useEffect(() => {
    if (isComplete) setIsPlaying(false);
  }, [isComplete]);

  useEffect(() => {
    currentSpeedRef.current = baseMsPerMonth;
  }, [baseMsPerMonth]);

  const reset = () => {
    setIsPlaying(false);
    setDay(1); setMonth(0); setYear(1824);
    prevYearRef.current = 1824;
    setCurrentEvents([]);
    setEventOpacity(0);
  };

  const addSpeedRange = () => {
    setSpeedRanges([...speedRanges, {
      id: Date.now(),
      startDay: 1, startMonth: 0, startYear: 1824,
      endDay: 31, endMonth: 11, endYear: 1824,
      speed: 8000,
      startNum: dateToNum(1, 0, 1824),
      endNum: dateToNum(31, 11, 1824)
    }]);
  };

  const updateRange = (id, field, value) => {
    setSpeedRanges(ranges => ranges.map(r => {
      if (r.id !== id) return r;
      const updated = { ...r, [field]: value };
      updated.startNum = dateToNum(updated.startDay, updated.startMonth, updated.startYear);
      updated.endNum = dateToNum(updated.endDay, updated.endMonth, updated.endYear);
      return updated;
    }));
  };

  const removeRange = (id) => setSpeedRanges(ranges => ranges.filter(r => r.id !== id));

  const formattedDay = String(day).padStart(2, '0');
  const inputStyle = { background: '#111', border: '1px solid #333', color: '#fff', padding: '4px 6px', borderRadius: 3, fontSize: 11, width: 50, textAlign: 'center' };
  const selectStyle = { ...inputStyle, width: 60 };

  return (
    <div style={{
      minHeight: '100vh',
      backgroundColor: '#000',
      display: 'flex',
      flexDirection: 'column',
      alignItems: 'flex-start',
      justifyContent: 'center',
      fontFamily: '"Archivo", sans-serif',
      position: 'relative',
      padding: '20px 10%'
    }}>
      <link href="https://fonts.googleapis.com/css2?family=Archivo+Black&family=Archivo:wght@500;600;700&display=swap" rel="stylesheet" />
      
      {/* Date Display */}
      <div style={{
        display: 'flex',
        flexDirection: 'column',
        alignItems: 'flex-start',
        color: '#fff',
        lineHeight: lineHeight
      }}>
        <span style={{
          fontFamily: '"Archivo", sans-serif',
          fontSize,
          fontWeight: 600,
          opacity: 0.7,
          fontVariantNumeric: 'tabular-nums'
        }}>
          {formattedDay}
        </span>
        <span style={{
          fontFamily: '"Archivo Black", sans-serif',
          fontSize,
          opacity: 0.85
        }}>
          {MONTHS[month]}
        </span>
        <span style={{
          fontFamily: '"Archivo Black", sans-serif',
          fontSize,
          fontVariantNumeric: 'tabular-nums'
        }}>
          {year}
        </span>
      </div>

      {/* Events */}
      <div style={{
        marginTop: fontSize * 0.35,
        minHeight: fontSize * 0.8
      }}>
        {currentEvents.map((event, i) => (
          <div key={`${event.year}-${i}`} style={{
            color: '#666',
            fontSize: fontSize * 0.14,
            fontWeight: 500,
            marginBottom: 4,
            opacity: eventOpacity,
            transition: 'opacity 0.3s ease-out'
          }}>
            {event.text}
          </div>
        ))}
      </div>

      {/* Progress */}
      <div style={{
        marginTop: fontSize * 0.3,
        width: '80%',
        maxWidth: 600,
        height: 2,
        backgroundColor: '#222',
        borderRadius: 1,
        overflow: 'hidden'
      }}>
        <div style={{
          width: `${Math.min(100, progress * 100)}%`,
          height: '100%',
          backgroundColor: '#555',
          transition: 'width 0.1s linear'
        }} />
      </div>

      {/* Controls Toggle */}
      <button
        onClick={() => setShowControls(!showControls)}
        style={{
          position: 'absolute',
          top: 16,
          right: 16,
          background: 'transparent',
          border: '1px solid #333',
          color: '#666',
          padding: '6px 12px',
          borderRadius: 4,
          cursor: 'pointer',
          fontSize: 11,
          fontFamily: 'inherit'
        }}
      >
        {showControls ? 'HIDE' : 'CONTROLS'}
      </button>

      {/* Controls */}
      {showControls && (
        <div style={{
          position: 'absolute',
          bottom: 24,
          left: '10%',
          display: 'flex',
          flexDirection: 'column',
          alignItems: 'flex-start',
          gap: 16,
          maxWidth: '80vw'
        }}>
          <div style={{ display: 'flex', gap: 12 }}>
            <button
              onClick={() => setIsPlaying(!isPlaying)}
              disabled={isComplete}
              style={{
                background: isPlaying ? '#333' : '#fff',
                color: isPlaying ? '#fff' : '#000',
                border: 'none',
                padding: '10px 28px',
                borderRadius: 4,
                cursor: isComplete ? 'not-allowed' : 'pointer',
                fontSize: 12,
                fontWeight: 700,
                fontFamily: 'inherit',
                opacity: isComplete ? 0.5 : 1
              }}
            >
              {isPlaying ? 'PAUSE' : 'PLAY'}
            </button>
            <button onClick={reset} style={{
              background: 'transparent',
              color: '#666',
              border: '1px solid #333',
              padding: '10px 20px',
              borderRadius: 4,
              cursor: 'pointer',
              fontSize: 12,
              fontWeight: 600,
              fontFamily: 'inherit'
            }}>
              RESET
            </button>
          </div>

          <div style={{ display: 'flex', gap: 30, color: '#666', fontSize: 11, flexWrap: 'wrap' }}>
            <div style={{ display: 'flex', flexDirection: 'column', alignItems: 'flex-start', gap: 4 }}>
              <label>SPEED: {(baseMsPerMonth / 1000).toFixed(1)}s/mo</label>
              <input type="range" min={200} max={10000} step={100} value={baseMsPerMonth}
                onChange={(e) => setBaseMsPerMonth(Number(e.target.value))}
                style={{ width: 100, accentColor: '#666' }} />
            </div>
            <div style={{ display: 'flex', flexDirection: 'column', alignItems: 'flex-start', gap: 4 }}>
              <label>SIZE: {fontSize}pt</label>
              <input type="range" min={32} max={300} step={4} value={fontSize}
                onChange={(e) => setFontSize(Number(e.target.value))}
                style={{ width: 100, accentColor: '#666' }} />
            </div>
            <div style={{ display: 'flex', flexDirection: 'column', alignItems: 'flex-start', gap: 4 }}>
              <label>LEADING: {lineHeight.toFixed(2)}</label>
              <input type="range" min={0.7} max={1.2} step={0.01} value={lineHeight}
                onChange={(e) => setLineHeight(Number(e.target.value))}
                style={{ width: 100, accentColor: '#666' }} />
            </div>
          </div>

          <div style={{ display: 'flex', flexDirection: 'column', alignItems: 'flex-start', gap: 8 }}>
            <button onClick={addSpeedRange} style={{
              background: 'transparent',
              color: '#888',
              border: '1px dashed #444',
              padding: '5px 14px',
              borderRadius: 4,
              cursor: 'pointer',
              fontSize: 10,
              fontFamily: 'inherit'
            }}>
              + DATE RANGE
            </button>
            
            {speedRanges.map(range => (
              <div key={range.id} style={{
                display: 'flex',
                alignItems: 'center',
                gap: 6,
                padding: '6px 10px',
                background: '#111',
                borderRadius: 4,
                border: '1px solid #222',
                flexWrap: 'wrap',
                fontSize: 10
              }}>
                <input type="number" min={1} max={31} value={range.startDay}
                  onChange={(e) => updateRange(range.id, 'startDay', +e.target.value)} style={inputStyle} />
                <select value={range.startMonth} onChange={(e) => updateRange(range.id, 'startMonth', +e.target.value)} style={selectStyle}>
                  {MONTHS.map((m, i) => <option key={m} value={i}>{m}</option>)}
                </select>
                <input type="number" min={1824} max={2000} value={range.startYear}
                  onChange={(e) => updateRange(range.id, 'startYear', +e.target.value)} style={{...inputStyle, width: 55}} />
                <span style={{ color: '#444' }}>→</span>
                <input type="number" min={1} max={31} value={range.endDay}
                  onChange={(e) => updateRange(range.id, 'endDay', +e.target.value)} style={inputStyle} />
                <select value={range.endMonth} onChange={(e) => updateRange(range.id, 'endMonth', +e.target.value)} style={selectStyle}>
                  {MONTHS.map((m, i) => <option key={m} value={i}>{m}</option>)}
                </select>
                <input type="number" min={1824} max={2000} value={range.endYear}
                  onChange={(e) => updateRange(range.id, 'endYear', +e.target.value)} style={{...inputStyle, width: 55}} />
                <span style={{ color: '#444' }}>@</span>
                <input type="number" min={100} max={30000} step={100} value={range.speed}
                  onChange={(e) => updateRange(range.id, 'speed', +e.target.value)} style={{...inputStyle, width: 55}} />
                <span style={{ color: '#333' }}>ms</span>
                <button onClick={() => removeRange(range.id)} style={{
                  background: 'transparent', border: 'none', color: '#555', cursor: 'pointer', fontSize: 14, padding: '0 2px'
                }}>×</button>
              </div>
            ))}
          </div>

          {isComplete && <div style={{ color: '#555', fontSize: 11, letterSpacing: '0.1em' }}>TIMELINE COMPLETE</div>}
        </div>
      )}
    </div>
  );
}
