import { useState } from 'react'

const API = '/api'

function App() {
  const [topic, setTopic] = useState('')
  const [style, setStyle] = useState('')
  const [loading, setLoading] = useState(false)
  const [result, setResult] = useState(null)
  const [error, setError] = useState('')

  const handleGenerate = async () => {
    if (!topic.trim() || !style.trim()) return
    setLoading(true)
    setError('')
    setResult(null)
    try {
      const res = await fetch(`${API}/generate`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ topic, style }),
      })
      if (!res.ok) throw new Error(`HTTP ${res.status}`)
      const data = await res.json()
      setResult(data)
    } catch (e) {
      setError('生成失败: ' + e.message)
    }
    setLoading(false)
  }

  const handleRegenerate = async (step) => {
    setLoading(true)
    setError('')
    try {
      const res = await fetch(`${API}/regenerate`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          topic,
          style,
          step,
          previous_plan: result?.plan,
          previous_copy: result?.copy,
        }),
      })
      if (!res.ok) throw new Error(`HTTP ${res.status}`)
      const data = await res.json()
      setResult(data)
    } catch (e) {
      setError('重新生成失败: ' + e.message)
    }
    setLoading(false)
  }

  return (
    <div className="app">
      <header>
        <h1>AI 视觉内容生成器</h1>
        <p>输入主题和风格，AI Agent 自动完成策划 → 文案 → 提示词 → 绘图 → 评审</p>
      </header>

      <div className="form">
        <input
          value={topic}
          onChange={(e) => setTopic(e.target.value)}
          placeholder="输入主题，例如：夏日海滩度假"
          disabled={loading}
        />
        <input
          value={style}
          onChange={(e) => setStyle(e.target.value)}
          placeholder="输入风格，例如：赛博朋克、水墨画、极简"
          disabled={loading}
        />
        <button onClick={handleGenerate} disabled={loading || !topic.trim() || !style.trim()}>
          {loading ? '生成中...' : '开始生成'}
        </button>
      </div>

      {error && <div className="error">{error}</div>}

      {result && (
        <div className="result">
          <div className="grid">
            <section>
              <h2>1. 策划方案</h2>
              <dl>
                <dt>视觉元素</dt>
                <dd>{result.plan?.visual_elements?.join('、')}</dd>
                <dt>氛围</dt>
                <dd>{result.plan?.mood}</dd>
                <dt>构图</dt>
                <dd>{result.plan?.composition}</dd>
                <dt>色调</dt>
                <dd>{result.plan?.color_palette}</dd>
              </dl>
            </section>

            <section>
              <h2>2. 文案</h2>
              <h3>{result.copy?.title}</h3>
              <p className="tagline">{result.copy?.tagline}</p>
              <p>{result.copy?.description}</p>
            </section>

            <section>
              <h2>3. 绘图提示词</h2>
              <div className="prompt-box">
                <label>正向提示词</label>
                <pre>{result.prompt?.positive_prompt}</pre>
              </div>
              <div className="prompt-box">
                <label>负向提示词</label>
                <pre>{result.prompt?.negative_prompt}</pre>
              </div>
              <div className="prompt-params">
                Steps: {result.prompt?.steps} | CFG: {result.prompt?.cfg_scale}
                {' | '}
                {result.prompt?.width}x{result.prompt?.height}
              </div>
            </section>

            <section>
              <h2>4. 评审结果</h2>
              <div className="scores">
                {result.critique?.scores &&
                  Object.entries(result.critique.scores).map(([k, v]) => (
                    <div key={k} className="score-item">
                      <span>{k}</span>
                      <div className="score-bar">
                        <div style={{ width: `${v * 10}%` }} />
                      </div>
                      <span>{v}/10</span>
                    </div>
                  ))}
              </div>
              <div className="overall">
                综合评分: <strong>{result.critique?.overall_score}</strong>
              </div>
              <p>{result.critique?.feedback}</p>
              <p className="suggestions">{result.critique?.suggestions}</p>
            </section>
          </div>

          {result.image_base64 ? (
            <section className="image-section">
              <h2>5. 生成图片</h2>
              <img
                src={`data:image/png;base64,${result.image_base64}`}
                alt="AI 生成图片"
              />
            </section>
          ) : (
            result.image_error && (
              <div className="error" style={{ marginTop: 16 }}>
                图片生成失败: {result.image_error}
              </div>
            )
          )}

          <div className="actions">
            <button onClick={() => handleRegenerate('prompt')} disabled={loading}>
              重新生成提示词与图片
            </button>
            <button onClick={() => handleRegenerate('image')} disabled={loading}>
              仅重新生成图片
            </button>
          </div>
        </div>
      )}
    </div>
  )
}

export default App
