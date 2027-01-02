"""Copy the second stage with the same validated Runpod copier."""
import runpod_pull

runpod_pull.REMOTE=runpod_pull.REMOTE.replace('/tmp/fto-trial','/tmp/fto-next').replace('axis1245','axis1408')
runpod_pull.PATTERN=__import__('re').compile(
    r'data/search/axis1408\.(22|23)/(plan|[0-9]{7})\.json')

if __name__=='__main__':
    raise SystemExit(runpod_pull.main())
