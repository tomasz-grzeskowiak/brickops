import { Link } from 'react-router'
import { BrickMark } from '../components/ui'

export default function NotFound() {
  return (
    <div className="mx-auto flex max-w-xl flex-col items-center px-4 py-24 text-center">
      <BrickMark className="h-10 w-14" />
      <h1 className="mt-6 text-3xl font-bold">This page is not on the line</h1>
      <p className="mt-2 text-steel">The address does not match any page of the case study.</p>
      <Link to="/" className="mt-6 rounded-lg bg-midnight px-4 py-2 font-semibold text-white">Back to the start</Link>
    </div>
  )
}
