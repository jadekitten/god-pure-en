cd "$(dirname "$0")/.."; export PYTHONUTF8=1
rm -f mov/new/*.png; python tools/opening.py; cd mov
{ echo '<?xml version="1.0"?><str-replace version="0.2">'; for k in $(cat new/list.txt); do printf '<replace frame="%d">new/%04d.png</replace>\n' $k $k; done; echo '</str-replace>'; } > rep.xml
cp raw/OPENNING.str en.str; java -jar jpsxdec_v1-00_rev3921/jpsxdec.jar -x en.idx -i 0 -replaceframes rep.xml > rep.log 2>&1; tail -1 rep.log
