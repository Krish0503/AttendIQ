import React, { useEffect, useRef, useState } from 'react'
import { createRoot } from 'react-dom/client'
import {
  ArrowRight,
  ArrowUp,
  ArrowDown,
  Check,
  Menu,
  X,
  Sparkles,
  KeyRound,
  Image,
  Mic,
  ScanFace,
  ClipboardCheck,
  QrCode,
  ChartNoAxesColumn,
  AudioLines,
  GraduationCap,
  Camera,
  ChevronRight,
  BookOpen,
  CircleCheck,
} from 'lucide-react'
import {
  SiHtml5,
  SiCss,
  SiJavascript,
  SiReact,
  SiPython,
  SiStreamlit,
  SiSupabase,
  SiDlib,
  SiScikitlearn,
  SiPytorch,
  SiNumpy,
  SiPandas,
} from 'react-icons/si'
import './style.css'

const appUrl = import.meta.env.VITE_APP_URL || 'http://127.0.0.1:8501/'
const links = [
  ['home', 'Home'],
  ['features', 'Features'],
  ['how-it-works', 'How it works'],
  ['tech-stack', 'Tech stack'],
]
const students = ['Aarav Mehta', 'Priya Shah', 'Noah James', 'Mia Chen']

function Logo() {
  return (
    <a href="#home" className="brand" aria-label="AttendIQ home">
      <img src="/attendiq.svg" width="36" height="36" alt="" />
      AttendIQ
    </a>
  )
}

function Start({ light = false }) {
  return (
    <a className={'start' + (light ? ' light' : '')} href={appUrl}>
      Start AI Attendance <ArrowRight aria-hidden="true" strokeWidth={2.3} />
    </a>
  )
}

function Header() {
  const [open, setOpen] = useState(false)
  const [current, setCurrent] = useState('home')
  const toggle = useRef(null)
  useEffect(() => {
    const regions = links.map(([id]) => document.getElementById(id))
    const track = () => {
      const active = regions.filter(
        (el) => el.getBoundingClientRect().top <= window.innerHeight * 0.35,
      )
      setCurrent(active.at(-1)?.id || 'home')
    }
    const escape = (e) => {
      if (e.key === 'Escape' && open) {
        setOpen(false)
        toggle.current?.focus()
      }
    }
    track()
    window.addEventListener('scroll', track, { passive: true })
    window.addEventListener('keydown', escape)
    return () => {
      window.removeEventListener('scroll', track)
      window.removeEventListener('keydown', escape)
    }
  }, [open])
  return (
    <header
      onBlur={(e) => {
        if (!e.currentTarget.contains(e.relatedTarget)) setOpen(false)
      }}
    >
      <div
        className="nav-wrap"
        onClick={(e) => {
          if (e.target.closest('a')) setOpen(false)
        }}
      >
        <Logo />
        <button
          className="nav-toggle"
          type="button"
          ref={toggle}
          aria-label={open ? 'Close navigation' : 'Open navigation'}
          aria-controls="nav"
          aria-expanded={open}
          onClick={() => setOpen(!open)}
        >
          {open ? <X /> : <Menu />}
        </button>
        <nav aria-label="Main" id="nav" className={open ? 'open' : ''}>
          {links.map(([id, text]) => (
            <a key={id} href={'#' + id} aria-current={current === id ? 'location' : undefined}>
              {text}
            </a>
          ))}
        </nav>
        <Start light />
      </div>
    </header>
  )
}

function Portrait({ index = 0 }) {
  return <span className={'portrait student-' + index} aria-hidden="true" />
}

function FacePhoto() {
  return (
    <div className="photo">
      <Portrait />
      <div className="scan">
        <i />
        <i />
        <i />
        <i />
        <b />
      </div>
      <div className="match">
        <span>
          <Check size={15} strokeWidth={3.2} />
        </span>
        Face matched
      </div>
    </div>
  )
}

function Wave() {
  const bars = [
    6, 11, 8, 15, 24, 13, 8, 20, 31, 24, 13, 20, 9, 6, 12, 17, 29, 36, 21, 11, 24, 17, 9, 6, 14, 9,
    17, 11, 6,
  ]
  return (
    <div className="wave" aria-hidden="true">
      <span>
        <Mic size={20} />
      </span>
      <div>
        {bars.map((h, i) => (
          <i key={i} style={{ height: h + '%', animationDelay: -i * 0.13 + 's' }} />
        ))}
      </div>
    </div>
  )
}

function Roster({ count = 3 }) {
  return (
    <div className="roster">
      <div className="roster-title">
        <ClipboardCheck />
        Attendance
        <span>
          {count}/{count}
        </span>
      </div>
      {students.slice(0, count).map((student, i) => (
        <div className="person" key={student}>
          <Portrait index={i} />
          {student}
          <span className="status">
            <Check strokeWidth={3} />
            Present
          </span>
        </div>
      ))}
    </div>
  )
}

function Flourish({ type }) {
  if (type === 'arrow')
    return (
      <svg className="curl" aria-hidden="true" viewBox="0 0 150 104" fill="none">
        <path d="M140 18C92 -2 54 7 55 34C56 55 91 45 79 25C68 6 13 32 14 88M4 73Q11 85 14 93L31 79" />
      </svg>
    )
  return (
    <svg className="rays" aria-hidden="true" viewBox="0 0 80 74" fill="none">
      <path d="M11 41Q13 32 18 10M30 47Q44 32 57 21M42 62L71 56" />
    </svg>
  )
}

function Hero() {
  return (
    <section className="hero" id="home" aria-labelledby="title">
      <div className="scene">
        <div className="intro">
          <div className="welcome">
            <Sparkles size={17} fill="currentColor" strokeWidth={1.6} />
            Welcome to AttendIQ
          </div>
          <h1 id="title">
            AI-Powered
            <br />
            Attendance
            <br />
            <span>
              System
              <svg viewBox="0 0 360 27" aria-hidden="true" preserveAspectRatio="none">
                <path d="M3 21Q142 -7 350 11Q361 13 353 17Q164 5 8 26Q-2 27 3 21Z" />
              </svg>
            </span>
          </h1>
          <p>
            Take attendance with a class photo or a voice recording. Review the matches and save
            your class record.
          </p>
          <div className="actions">
            <Start />
            <a className="explore" href="#how-it-works">
              See how it works <ArrowDown size={18} />
            </a>
          </div>
        </div>
        <div className="decor" aria-hidden="true">
          <div className="left-art">
            <Flourish type="arrow" />
            <FacePhoto />
          </div>
          <div className="right-art">
            <Flourish />
            <Roster />
            <Wave />
          </div>
        </div>
      </div>
    </section>
  )
}

const features = [
  [
    ScanFace,
    'Face recognition',
    'Upload classroom photos or take one on the spot. See which enrolled students appear in each shot.',
  ],
  [
    AudioLines,
    'Voice attendance',
    'Record students saying “I am present” one at a time. Check the matches against enrolled voice profiles.',
  ],
  [
    QrCode,
    'Subject invitations',
    'Share a QR code, a class link or a short subject code. Students can join from their own portal.',
  ],
  [
    ClipboardCheck,
    'Teacher review',
    'Check the proposed attendance list before saving. Discard the results and try again if you spot a mistake.',
  ],
  [
    GraduationCap,
    'Student portal',
    'See classes attended and classes recorded for each subject, all in one place.',
  ],
  [
    ChartNoAxesColumn,
    'Class history',
    'Look back at each session by date, subject and number of students present.',
  ],
]
function Features() {
  return (
    <section className="block" id="features" aria-labelledby="feature-title">
      <div className="wrap">
        <div className="tag">Features</div>
        <h2 id="feature-title">
          One classroom. <em>Two ways to check in.</em>
        </h2>
        <div className="features">
          {features.map(([Icon, title, body]) => (
            <article key={title}>
              <div className="glyph">
                <Icon />
              </div>
              <h3>{title}</h3>
              <p>{body}</p>
            </article>
          ))}
        </div>
      </div>
    </section>
  )
}

const steps = [
  [
    'Set up your subject',
    'Create a subject in the teacher portal. Share the code with your students so they can join.',
  ],
  [
    'Capture attendance',
    'Choose your subject, then take a class photo or record students speaking one at a time.',
  ],
  [
    'Review and save',
    'Check each student’s status. Once you confirm, the session appears in your class history and each student’s portal.',
  ],
]
function Example({ step }) {
  if (step === 0)
    return (
      <div className="sample-subject">
        <div className="glyph">
          <BookOpen />
        </div>
        <h3>Computer Science</h3>
        <p>Section A</p>
        <div className="join">
          <QrCode size={38} />
          <div>
            <small>Subject code</small>
            <strong>CS101</strong>
          </div>
        </div>
      </div>
    )
  if (step === 1)
    return (
      <div className="sample-capture">
        <div>
          <Camera />
          Classroom photo
        </div>
        <div className="sample-grid">
          {students.map((s, i) => (
            <Portrait index={i} key={s} />
          ))}
        </div>
        <Wave />
      </div>
    )
  return (
    <div className="sample-done">
      <Roster count={4} />
      <div>
        <CircleCheck size={18} />
        Attendance saved
      </div>
    </div>
  )
}

function Walkthrough() {
  const [step, setStep] = useState(0)
  return (
    <section className="block walkthrough" id="how-it-works" aria-labelledby="walk-title">
      <div className="wrap split">
        <div>
          <div className="tag">How it works</div>
          <h2 id="walk-title">
            From roster to <em>record.</em>
          </h2>
          <div className="steps">
            {steps.map(([title, copy], i) => (
              <button
                key={title}
                type="button"
                aria-pressed={i === step}
                aria-controls="example"
                onClick={() => setStep(i)}
              >
                <span className="number">0{i + 1}</span>
                <span>
                  <strong>{title}</strong>
                  {step === i && <span className="step-copy">{copy}</span>}
                </span>
                <ChevronRight size={20} />
              </button>
            ))}
          </div>
        </div>
        <div id="example" className="demo" aria-live="polite">
          <div key={step} className="demo-inner">
            <Example step={step} />
          </div>
          <div className="demo-caption">
            Example class <span>·</span> Step {step + 1} of 3
          </div>
        </div>
      </div>
    </section>
  )
}

const technologies = [
  [
    'Landing page',
    [
      [SiHtml5, 'HTML', '#df4b1e'],
      [SiCss, 'CSS', '#5932a0'],
      [SiJavascript, 'JavaScript', '#bd8500'],
      [SiReact, 'React.js', '#08789a'],
    ],
  ],
  [
    'Attendance app',
    [
      [SiPython, 'Python', '#336c9c'],
      [SiStreamlit, 'Streamlit', '#ef3946'],
      [SiSupabase, 'Supabase', '#189769'],
    ],
  ],
  [
    'Face & voice recognition',
    [
      [SiDlib, 'Dlib', '#172337'],
      [SiScikitlearn, 'scikit-learn', '#e57f19'],
      [SiPytorch, 'PyTorch', '#df492e'],
      [AudioLines, 'Resemblyzer', '#6745cf'],
      [Mic, 'librosa', '#a54178'],
    ],
  ],
  [
    'Data processing',
    [
      [SiNumpy, 'NumPy', '#3575a8'],
      [SiPandas, 'pandas', '#211557'],
    ],
  ],
  [
    'App utilities',
    [
      [QrCode, 'Segno', '#5447d3'],
      [KeyRound, 'bcrypt', '#0a8565'],
      [Image, 'Pillow', '#416186'],
    ],
  ],
]
function Stack() {
  return (
    <section className="block stack" id="tech-stack" aria-labelledby="stack-title">
      <div className="wrap">
        <div className="tag">Tech stack</div>
        <h2 id="stack-title">
          Behind <em>AttendIQ.</em>
        </h2>
        {technologies.map(([group, list]) => (
          <div className="tech-row" key={group}>
            <h3>{group}</h3>
            <div>
              {list.map(([Icon, name, color]) => (
                <span key={name}>
                  <Icon color={color} aria-hidden="true" />
                  {name}
                </span>
              ))}
            </div>
          </div>
        ))}
      </div>
    </section>
  )
}
function App() {
  return (
    <>
      <Header />
      <main>
        <Hero />
        <Features />
        <Walkthrough />
        <Stack />
      </main>
      <footer>
        <div className="wrap">
          <div className="closing">
            <h2>Ready for class?</h2>
            <Start light />
          </div>
          <div className="footline">
            <Logo />
            <a href="#home">
              Back to top <ArrowUp size={18} />
            </a>
          </div>
        </div>
      </footer>
    </>
  )
}

createRoot(document.getElementById('root')).render(<App />)
